"""Persistent interactive Bash sessions backed by Linux PTYs.

Each session owns one Bash process and one PTY master for its lifetime. A
WebSocket carries terminal input to the PTY and streams PTY output back.
"""
from __future__ import annotations

import asyncio
import fcntl
import json
import os
import pty
import secrets
import signal
import struct
import subprocess
import termios
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from .terminal import manager, _loopback_host

router = APIRouter(prefix="/api/v1/terminal", tags=["persistent terminal"])

MAX_SESSIONS = 4
MAX_SCROLLBACK_BYTES = 256 * 1024
SESSION_IDLE_SECONDS = 8 * 60 * 60
# Keep disconnected sessions briefly so a dropped WebSocket can reconnect,
# then reclaim their PTYs instead of exhausting the four-session limit.
SESSION_DISCONNECTED_SECONDS = 60
MIN_TERMINAL_COLS = 20
MAX_TERMINAL_COLS = 300
MIN_TERMINAL_ROWS = 5
MAX_TERMINAL_ROWS = 120


@dataclass
class TerminalSession:
    id: str
    process: subprocess.Popen[bytes]
    master_fd: int
    created_at: float = field(default_factory=time.time)
    last_activity: float = field(default_factory=time.time)
    output: bytearray = field(default_factory=bytearray)
    lock: threading.RLock = field(default_factory=threading.RLock)
    attached: bool = False
    closed: bool = False

    def append_output(self, data: bytes) -> None:
        with self.lock:
            self.output.extend(data)
            if len(self.output) > MAX_SCROLLBACK_BYTES:
                del self.output[:-MAX_SCROLLBACK_BYTES]
            self.last_activity = time.time()

    def snapshot_output(self) -> bytes:
        with self.lock:
            return bytes(self.output)


class PersistentTerminalManager:
    """Owns bounded, reconnectable PTY-backed interactive Bash sessions."""

    def __init__(self, home: Path | None = None):
        self.home = Path(home or Path.home()).resolve()
        self._sessions: dict[str, TerminalSession] = {}
        self._lock = threading.RLock()

    @staticmethod
    def _set_controlling_terminal() -> None:
        os.setsid()
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)

    @staticmethod
    def _winsize(fd: int, cols: int, rows: int) -> None:
        cols = max(MIN_TERMINAL_COLS, min(MAX_TERMINAL_COLS, int(cols)))
        rows = max(MIN_TERMINAL_ROWS, min(MAX_TERMINAL_ROWS, int(rows)))
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def _cleanup_expired(self) -> None:
        now = time.time()
        expired: list[str] = []
        with self._lock:
            for session_id, session in self._sessions.items():
                disconnected_at = max(session.created_at, session.last_activity)
                disconnected_too_long = (
                    not session.attached
                    and now - disconnected_at > SESSION_DISCONNECTED_SECONDS
                )
                idle_too_long = now - session.last_activity > SESSION_IDLE_SECONDS
                if disconnected_too_long or idle_too_long or session.process.poll() is not None:
                    expired.append(session_id)
        for session_id in expired:
            self.close_session(session_id)

    def create_session(self, cols: int = 80, rows: int = 24) -> dict[str, Any]:
        self._cleanup_expired()
        with self._lock:
            if len(self._sessions) >= MAX_SESSIONS:
                raise RuntimeError(f"Maximum of {MAX_SESSIONS} terminal sessions reached.")
            master_fd, slave_fd = pty.openpty()
            try:
                self._winsize(slave_fd, cols, rows)
                env = {
                    "PATH": os.environ.get("PATH", "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"),
                    "HOME": str(self.home),
                    "USER": os.environ.get("USER", "delta"),
                    "LOGNAME": os.environ.get("LOGNAME", os.environ.get("USER", "delta")),
                    "SHELL": "/bin/bash",
                    "TERM": "xterm-256color",
                    "LANG": os.environ.get("LANG", "C.UTF-8"),
                    "HISTFILE": str(self.home / ".delta_terminal_history"),
                    "HISTCONTROL": "ignoredups:erasedups",
                    "PS1": "\\[\\e]777;delta-ai-status:$?\\a\\]\\u@delta-ai:\\w\\$ ",
                }
                process = subprocess.Popen(
                    ["/bin/bash", "--noprofile", "--norc", "-i"],
                    stdin=slave_fd,
                    stdout=slave_fd,
                    stderr=slave_fd,
                    cwd=str(self.home),
                    env=env,
                    close_fds=True,
                    preexec_fn=self._set_controlling_terminal,
                )
            except Exception:
                os.close(master_fd)
                os.close(slave_fd)
                raise
            os.close(slave_fd)
            os.set_blocking(master_fd, False)
            session = TerminalSession(uuid.uuid4().hex, process, master_fd)
            self._sessions[session.id] = session
            return {"session_id": session.id, "pid": process.pid, "status": "running"}

    def get(self, session_id: str) -> TerminalSession:
        with self._lock:
            session = self._sessions.get(session_id)
        if session is None or session.closed:
            raise KeyError("Terminal session not found.")
        if session.process.poll() is not None:
            raise RuntimeError("Terminal shell has exited.")
        return session

    def write(self, session: TerminalSession, data: str) -> None:
        if len(data) > 16384:
            raise ValueError("Terminal input is limited to 16 KiB per message.")
        payload = data.encode("utf-8")
        with session.lock:
            if session.closed or session.process.poll() is not None:
                raise RuntimeError("Terminal session is not running.")
            view = memoryview(payload)
            while view:
                try:
                    written = os.write(session.master_fd, view)
                    view = view[written:]
                except BlockingIOError:
                    time.sleep(0.01)
            session.last_activity = time.time()

    def resize(self, session: TerminalSession, cols: int, rows: int) -> None:
        self._winsize(session.master_fd, cols, rows)
        session.last_activity = time.time()

    def close_session(self, session_id: str) -> bool:
        with self._lock:
            session = self._sessions.pop(session_id, None)
        if session is None:
            return False
        with session.lock:
            if session.closed:
                return True
            session.closed = True
            try:
                os.killpg(session.process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                session.process.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(session.process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                session.process.wait(timeout=1.5)
            try:
                os.close(session.master_fd)
            except OSError:
                pass
        return True

    def close_all(self) -> None:
        with self._lock:
            session_ids = list(self._sessions)
        for session_id in session_ids:
            self.close_session(session_id)


terminal_sessions = PersistentTerminalManager()


def _require_http_token(
    request: Request,
    authorization: str | None = Header(default=None),
    x_delta_client: str | None = Header(default=None),
) -> None:
    host = request.headers.get("host", "").split(":", 1)[0].lower()
    origin = request.headers.get("origin", "")
    expected = f"{request.url.scheme}://{request.headers.get('host', '')}"
    if not _loopback_host(host) or not secrets.compare_digest(origin, expected):
        raise HTTPException(status_code=403, detail="A same-origin loopback Delta AI UI request is required.")
    if x_delta_client != "delta-ai-ui":
        raise HTTPException(status_code=403, detail="Delta AI UI request header is required.")
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not supplied or not secrets.compare_digest(supplied, manager.token):
        raise HTTPException(status_code=401, detail="Terminal authorization required.")


class CreateSessionRequest(BaseModel):
    cols: int = Field(default=80, ge=MIN_TERMINAL_COLS, le=MAX_TERMINAL_COLS)
    rows: int = Field(default=24, ge=MIN_TERMINAL_ROWS, le=MAX_TERMINAL_ROWS)


@router.post("/sessions")
def create_terminal_session(payload: CreateSessionRequest, _: None = Depends(_require_http_token)):
    try:
        return terminal_sessions.create_session(payload.cols, payload.rows)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except OSError as exc:
        raise HTTPException(status_code=503, detail=f"Unable to create PTY: {exc}") from exc


@router.post("/sessions/{session_id}/close")
def close_terminal_session(session_id: str, _: None = Depends(_require_http_token)):
    if not terminal_sessions.close_session(session_id):
        raise HTTPException(status_code=404, detail="Terminal session not found.")
    return {"closed": True, "session_id": session_id}


@router.websocket("/sessions/{session_id}/ws")
async def terminal_websocket(websocket: WebSocket, session_id: str):
    host = websocket.headers.get("host", "").split(":", 1)[0].lower()
    origin = websocket.headers.get("origin", "")
    expected = f"{websocket.url.scheme.replace('ws', 'http')}://{websocket.headers.get('host', '')}"
    if not _loopback_host(host) or not secrets.compare_digest(origin, expected):
        await websocket.close(code=1008, reason="Loopback same-origin access required.")
        return
    try:
        session = terminal_sessions.get(session_id)
    except (KeyError, RuntimeError):
        await websocket.close(code=1008, reason="Terminal session unavailable.")
        return

    await websocket.accept()
    try:
        auth_message = await asyncio.wait_for(websocket.receive_json(), timeout=5)
        supplied = str(auth_message.get("token", "")) if isinstance(auth_message, dict) else ""
        if not isinstance(auth_message, dict) or auth_message.get("type") != "auth" or not secrets.compare_digest(supplied, manager.token):
            await websocket.close(code=1008, reason="Terminal authorization failed.")
            return
        with session.lock:
            if session.attached:
                await websocket.close(code=1013, reason="This terminal session is already attached.")
                return
            session.attached = True
        await websocket.send_json({"type": "ready", "session_id": session.id, "pid": session.process.pid})
        if auth_message.get("replay", True):
            buffered = session.snapshot_output()
            if buffered:
                await websocket.send_text(buffered.decode("utf-8", errors="replace"))

        loop = asyncio.get_running_loop()
        stopped = asyncio.Event()
        output_queue: asyncio.Queue[bytes | None] = asyncio.Queue(maxsize=16)
        reader_paused = False

        def read_pty() -> None:
            nonlocal reader_paused
            try:
                chunk = os.read(session.master_fd, 65536)
            except BlockingIOError:
                return
            except OSError:
                chunk = b""
            if chunk:
                session.append_output(chunk)
                output_queue.put_nowait(chunk)
                if output_queue.full():
                    loop.remove_reader(session.master_fd)
                    reader_paused = True
            else:
                # PTY masters commonly report EIO when the slave closes.
                loop.remove_reader(session.master_fd)
                output_queue.put_nowait(None)

        async def stream_output() -> None:
            nonlocal reader_paused
            while True:
                chunk = await output_queue.get()
                try:
                    if chunk is None:
                        await websocket.send_json({
                            "type": "exit",
                            "exit_code": session.process.poll(),
                        })
                        stopped.set()
                        return
                    await websocket.send_text(chunk.decode("utf-8", errors="replace"))
                finally:
                    output_queue.task_done()
                if reader_paused and not output_queue.full() and session.process.poll() is None:
                    loop.add_reader(session.master_fd, read_pty)
                    reader_paused = False

        loop.add_reader(session.master_fd, read_pty)
        output_task = asyncio.create_task(stream_output())
        try:
            while not stopped.is_set():
                receive_task = asyncio.create_task(websocket.receive_text())
                stopped_task = asyncio.create_task(stopped.wait())
                done, pending = await asyncio.wait(
                    {receive_task, stopped_task},
                    return_when=asyncio.FIRST_COMPLETED,
                )
                for task in pending:
                    task.cancel()
                if stopped_task in done and stopped_task.result():
                    break
                message = receive_task.result()
                if len(message) > 20000:
                    await websocket.close(code=1009, reason="Terminal input message too large.")
                    break
                payload = json.loads(message)
                if not isinstance(payload, dict):
                    continue
                kind = payload.get("type")
                if kind == "input":
                    data = payload.get("data", "")
                    if not isinstance(data, str):
                        continue
                    try:
                        terminal_sessions.write(session, data)
                    except (ValueError, RuntimeError) as exc:
                        await websocket.send_json({"type": "error", "message": str(exc)})
                elif kind == "resize":
                    try:
                        terminal_sessions.resize(session, int(payload.get("cols", 80)), int(payload.get("rows", 24)))
                    except (ValueError, OSError):
                        await websocket.send_json({"type": "error", "message": "Invalid terminal dimensions."})
                elif kind == "ping":
                    await websocket.send_json({"type": "pong"})
        except WebSocketDisconnect:
            pass
        finally:
            loop.remove_reader(session.master_fd)
            output_task.cancel()
            await asyncio.gather(output_task, return_exceptions=True)
            with session.lock:
                session.attached = False
                # Start the reconnect grace period when the socket detaches.
                session.last_activity = time.time()
    except (asyncio.TimeoutError, json.JSONDecodeError, RuntimeError):
        await websocket.close(code=1008, reason="Invalid terminal handshake or message.")
