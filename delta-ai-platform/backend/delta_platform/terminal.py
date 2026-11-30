"""Local, policy-checked PTY execution bridge.

The bridge is intentionally available only to a loopback-hosted UI. Ordinary
commands start immediately after local authentication and safety validation.
"""
from __future__ import annotations

import json
import os
import pty
import re
import secrets
import select
import signal
import subprocess
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field

from .settings import settings

router = APIRouter(prefix="/api/v1/terminal", tags=["local terminal"])

MAX_OUTPUT = 64 * 1024
COMMAND_TIMEOUT_SECONDS = 120
BLOCKED_PATTERNS = (
    r"(^|[;&|\s])mkfs(?:\.|\s|$)",
    r"(^|[;&|\s])shutdown(?:\s|$)",
    r"(^|[;&|\s])reboot(?:\s|$)",
    r"(^|[;&|\s])poweroff(?:\s|$)",
    r"(^|[;&|\s])halt(?:\s|$)",
    r"(^|[;&|\s])dd\s+if=",
    r":\s*\(\)\s*\{",
    r"rm\s+-[^\n]*r[^\n]*f[^\n]*\s+/(?:\s|$)",
)


def _loopback_host(host: str) -> bool:
    return host in {"127.0.0.1", "localhost", "[::1]", "::1"}


def _origin_is_local(request: Request) -> bool:
    host = request.headers.get("host", "").split(":", 1)[0].lower()
    origin = request.headers.get("origin", "")
    expected = f"{request.url.scheme}://{request.headers.get('host', '')}"
    return _loopback_host(host) and secrets.compare_digest(origin, expected)


class TerminalManager:
    """In-memory proposal/session manager with a private on-disk audit log."""

    def __init__(self, data_dir: Path, home: Path | None = None):
        self.data_dir = Path(data_dir)
        self.home = Path(home or Path.home())
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.token_path = self.data_dir / "terminal.token"
        self.audit_path = self.data_dir / "terminal-audit.jsonl"
        self.token = self._load_or_create_token()
        self._lock = threading.RLock()
        self._items: dict[str, dict[str, Any]] = {}

    def _load_or_create_token(self) -> str:
        try:
            descriptor = os.open(self.token_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            token = self.token_path.read_text(encoding="utf-8").strip()
            if len(token) < 40:
                raise RuntimeError("Terminal token file is invalid; remove it locally to rotate the token.")
            return token
        token = secrets.token_urlsafe(48)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(token + "\n")
        try:
            os.chmod(self.token_path, 0o600)
        except OSError:
            pass
        return token

    def _audit(self, event: str, item: dict[str, Any]) -> None:
        record = {
            "time": time.time(),
            "event": event,
            "id": item["id"],
            "command": item["command"],
            "status": item["status"],
            "exit_code": item.get("exit_code"),
        }
        descriptor = os.open(self.audit_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.chmod(self.audit_path, 0o600)
        except OSError:
            pass
        with os.fdopen(descriptor, "a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")

    @staticmethod
    def validate_command(command: str) -> None:
        if not command or not command.strip() or len(command) > 4000 or "\x00" in command:
            raise ValueError("Command must contain 1–4000 characters.")
        if any(re.search(pattern, command, re.IGNORECASE) for pattern in BLOCKED_PATTERNS):
            raise ValueError("This system-level destructive command is blocked by the local safety policy.")

    def propose(self, command: str) -> dict[str, Any]:
        """Start an ordinary, policy-checked command immediately."""
        self.validate_command(command)
        with self._lock:
            if any(item["status"] in {"starting", "running", "stopping"} for item in self._items.values()):
                raise RuntimeError("A terminal command is already running.")
            item = {
                "id": uuid.uuid4().hex,
                "command": command,
                "status": "starting",
                "output": "",
                "exit_code": None,
                "created_at": time.time(),
            }
            self._items[item["id"]] = item
            self._audit("execution_requested", item)
            thread = threading.Thread(target=self._run, args=(item["id"],), daemon=True)
            thread.start()
            return self.public_item(item)

    def reject(self, proposal_id: str) -> dict[str, Any]:
        with self._lock:
            item = self._get(proposal_id)
            if item["status"] != "pending_approval":
                raise ValueError("Only a pending proposal can be rejected.")
            item["status"] = "rejected"
            self._audit("rejected", item)
            return self.public_item(item)

    def approve(self, proposal_id: str) -> dict[str, Any]:
        with self._lock:
            item = self._get(proposal_id)
            if item["status"] != "pending_approval":
                raise ValueError("This proposal is no longer awaiting approval.")
            if any(other["status"] in {"starting", "running"} for other in self._items.values()):
                raise RuntimeError("A terminal command is already running.")
            item["status"] = "starting"
            self._audit("approved", item)
            thread = threading.Thread(target=self._run, args=(item["id"],), daemon=True)
            thread.start()
            return self.public_item(item)

    def _run(self, proposal_id: str) -> None:
        with self._lock:
            item = self._items.get(proposal_id)
            if not item:
                return
            command = item["command"]
        master_fd = slave_fd = None
        process = None
        try:
            master_fd, slave_fd = pty.openpty()
            process = subprocess.Popen(
                ["/bin/bash", "--noprofile", "--norc", "-lc", command],
                stdin=slave_fd,
                stdout=slave_fd,
                stderr=slave_fd,
                cwd=str(self.home),
                close_fds=True,
                start_new_session=True,
                env={key: os.environ[key] for key in ("PATH", "LANG", "LC_ALL", "TMPDIR") if key in os.environ} | {"HOME": str(self.home), "TERM": "xterm-256color"},
            )
            os.close(slave_fd)
            slave_fd = None
            os.set_blocking(master_fd, False)
            with self._lock:
                item = self._items[proposal_id]
                item["status"] = "running"
                item["pid"] = process.pid
                self._audit("started", item)

            started = time.monotonic()
            while True:
                ready, _, _ = select.select([master_fd], [], [], 0.1)
                if ready:
                    try:
                        chunk = os.read(master_fd, 4096)
                    except OSError:
                        chunk = b""
                    if chunk:
                        self._append_output(proposal_id, chunk.decode("utf-8", errors="replace"))
                if process.poll() is not None:
                    # Drain any bytes already buffered by the PTY.
                    while True:
                        try:
                            chunk = os.read(master_fd, 4096)
                        except OSError:
                            break
                        if not chunk:
                            break
                        self._append_output(proposal_id, chunk.decode("utf-8", errors="replace"))
                    break
                if time.monotonic() - started > COMMAND_TIMEOUT_SECONDS:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    with self._lock:
                        item = self._items[proposal_id]
                        item["status"] = "timed_out"
                        item["exit_code"] = process.returncode
                        self._audit("timed_out", item)
                    return
            with self._lock:
                item = self._items[proposal_id]
                item["status"] = "completed" if process.returncode == 0 else "failed"
                item["exit_code"] = process.returncode
                self._audit("finished", item)
        except Exception as exc:
            with self._lock:
                item = self._items[proposal_id]
                item["status"] = "failed"
                item["output"] = (item["output"] + f"\nTerminal bridge error: {exc}")[-MAX_OUTPUT:]
                item["exit_code"] = -1
                self._audit("failed", item)
            if process and process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        finally:
            for descriptor in (master_fd, slave_fd):
                if descriptor is not None:
                    try:
                        os.close(descriptor)
                    except OSError:
                        pass

    def _append_output(self, proposal_id: str, chunk: str) -> None:
        with self._lock:
            item = self._items[proposal_id]
            item["output"] = (item["output"] + chunk)[-MAX_OUTPUT:]

    def stop(self) -> dict[str, Any]:
        with self._lock:
            running = next((item for item in self._items.values() if item["status"] == "running"), None)
            if not running:
                raise ValueError("No running command to stop.")
            pid = running.get("pid")
            if pid:
                try:
                    os.killpg(pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
            running["status"] = "stopping"
            self._audit("stop_requested", running)
            return self.public_item(running)

    def state(self) -> dict[str, Any]:
        with self._lock:
            items = sorted(self._items.values(), key=lambda value: value["created_at"])[-20:]
            return {"connected": True, "items": [self.public_item(item) for item in items]}

    def _get(self, proposal_id: str) -> dict[str, Any]:
        if proposal_id not in self._items:
            raise KeyError("Proposal not found.")
        return self._items[proposal_id]

    @staticmethod
    def public_item(item: dict[str, Any]) -> dict[str, Any]:
        return {key: item[key] for key in ("id", "command", "status", "output", "exit_code", "created_at") if key in item}


manager = TerminalManager(settings.data_dir)


class ProposalRequest(BaseModel):
    command: str = Field(min_length=1, max_length=4000)


def _require_local_ui(request: Request, x_delta_client: str | None = Header(default=None)) -> None:
    if not _loopback_host(request.headers.get("host", "").split(":", 1)[0].lower()):
        raise HTTPException(status_code=403, detail="Terminal access is loopback-only.")
    if not _origin_is_local(request) or x_delta_client != "delta-ai-ui":
        raise HTTPException(status_code=403, detail="A same-origin Delta AI UI request is required.")
    if settings.host not in {"127.0.0.1", "localhost", "::1"}:
        raise HTTPException(status_code=503, detail="Terminal bridge disabled unless the server binds to loopback.")


def _require_token(
    request: Request,
    authorization: str | None = Header(default=None),
    x_delta_client: str | None = Header(default=None),
) -> None:
    _require_local_ui(request, x_delta_client)
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not supplied or not secrets.compare_digest(supplied, manager.token):
        raise HTTPException(status_code=401, detail="Terminal authorization required.")


@router.post("/bootstrap")
def terminal_bootstrap(request: Request, _: None = Depends(_require_local_ui)):
    return {"token": manager.token}


@router.post("/state")
def terminal_state(_: None = Depends(_require_token)):
    return manager.state()


@router.post("/proposals")
def create_proposal(payload: ProposalRequest, _: None = Depends(_require_token)):
    try:
        return manager.propose(payload.command)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/proposals/{proposal_id}/approve")
def approve_proposal(proposal_id: str, _: None = Depends(_require_token)):
    try:
        return manager.approve(proposal_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/proposals/{proposal_id}/reject")
def reject_proposal(proposal_id: str, _: None = Depends(_require_token)):
    try:
        return manager.reject(proposal_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/stop")
def stop_terminal(_: None = Depends(_require_token)):
    try:
        return manager.stop()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
