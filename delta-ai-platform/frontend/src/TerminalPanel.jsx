import { useEffect, useRef, useState } from "react";
import { Terminal as XTerm } from "@xterm/xterm";
import { FitAddon } from "@xterm/addon-fit";
import "@xterm/xterm/css/xterm.css";

export default function TerminalPanel({ t, onSessionChange }) {
  const hostRef = useRef(null);
  const terminalRef = useRef(null);
  const socketRef = useRef(null);
  const sessionRef = useRef("");
  const tokenRef = useRef("");
  const [connected, setConnected] = useState(false);
  const [starting, setStarting] = useState(true);
  const [error, setError] = useState("");
  const sessionChangeRef = useRef(onSessionChange);
  sessionChangeRef.current = onSessionChange;

  useEffect(() => {
    let disposed = false;
    let reconnectTimer = null;
    let reconnectCount = 0;
    let resizeObserver = null;
    let dataSubscription = null;
    let resizeSubscription = null;
    let terminal = null;
    let fit = null;

    const apiHeaders = (token) => ({
      "X-Delta-Client": "delta-ai-ui",
      ...(token ? { Authorization: "Bearer " + token } : {}),
      "Content-Type": "application/json"
    });

    async function post(path, token, body = {}) {
      const response = await fetch("/api/v1/terminal" + path, {
        method: "POST",
        headers: apiHeaders(token),
        body: JSON.stringify(body)
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || (t.terminalError + " (HTTP " + response.status + ")"));
      return data;
    }

    function connectWebSocket() {
      if (disposed || !sessionRef.current || !tokenRef.current) return;
      const scheme = window.location.protocol === "https:" ? "wss:" : "ws:";
      const socket = new WebSocket(
        scheme + "//" + window.location.host +
        "/api/v1/terminal/sessions/" + sessionRef.current + "/ws"
      );
      socketRef.current = socket;

      socket.onopen = () => {
        socket.send(JSON.stringify({ type: "auth", token: tokenRef.current, replay: reconnectCount === 0 }));
      };

      socket.onmessage = (event) => {
        const value = event.data;
        if (typeof value === "string" && value.startsWith("{")) {
          try {
            const message = JSON.parse(value);
            if (message.type === "ready") {
              reconnectCount = 0;
              setConnected(true);
              sessionChangeRef.current?.({sessionId:sessionRef.current,token:tokenRef.current,connected:true});
              setStarting(false);
              setError("");
              fit?.fit();
              return;
            }
            if (message.type === "exit") {
              setConnected(false);
              terminal?.write("\r\n[Shell exited · code " + message.exit_code + "]\r\n");
              return;
            }
            if (message.type === "error") {
              setError(message.message || t.terminalError);
              return;
            }
          } catch {
            // Ordinary terminal output can also begin with an opening brace.
          }
        }
        if (typeof value === "string") terminal?.write(value);
        else if (value instanceof ArrayBuffer) terminal?.write(new Uint8Array(value));
      };

      socket.onerror = () => {
        if (!disposed) setError(t.terminalError);
      };

      socket.onclose = () => {
        sessionChangeRef.current?.({sessionId:sessionRef.current,token:tokenRef.current,connected:false});
        if (disposed) return;
        setConnected(false);
        if (reconnectCount >= 6) {
          setError(t.terminalError);
          setStarting(false);
          return;
        }
        reconnectCount += 1;
        reconnectTimer = window.setTimeout(connectWebSocket, Math.min(500 * (2 ** (reconnectCount - 1)), 8000));
      };
    }

    async function start() {
      try {
        const bootstrap = await fetch("/api/v1/terminal/bootstrap", {
          method: "POST",
          headers: { "X-Delta-Client": "delta-ai-ui" }
        });
        const bootstrapData = await bootstrap.json().catch(() => ({}));
        if (!bootstrap.ok) throw new Error(bootstrapData.detail || t.terminalError);
        if (disposed) return;
        tokenRef.current = bootstrapData.token;

        const session = await post("/sessions", tokenRef.current, {
          cols: 90,
          rows: 28
        });
        if (disposed) {
          await post("/sessions/" + session.session_id + "/close", tokenRef.current);
          return;
        }
        sessionRef.current = session.session_id;

        terminal = new XTerm({
          cursorBlink: true,
          convertEol: false,
          scrollback: 5000,
          fontSize: 13,
          lineHeight: 1.25,
          fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
          theme: {
            background: "#111827",
            foreground: "#e5e7eb",
            cursor: "#f9fafb",
            selectionBackground: "#374151"
          }
        });
        fit = new FitAddon();
        terminal.loadAddon(fit);
        terminal.open(hostRef.current);
        terminalRef.current = terminal;
        fit.fit();

        dataSubscription = terminal.onData((data) => {
          const socket = socketRef.current;
          if (socket?.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify({ type: "input", data }));
          }
        });

        resizeSubscription = terminal.onResize(({ cols, rows }) => {
          const socket = socketRef.current;
          if (socket?.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify({ type: "resize", cols, rows }));
          }
        });

        resizeObserver = new ResizeObserver(() => {
          try { fit.fit(); } catch { /* host may be temporarily hidden */ }
        });
        resizeObserver.observe(hostRef.current);

        connectWebSocket();
      } catch (err) {
        if (!disposed) {
          setError(err.message || t.terminalError);
          setStarting(false);
        }
      }
    }

    start();

    return () => {
      disposed = true;
      sessionChangeRef.current?.({sessionId:sessionRef.current,token:tokenRef.current,connected:false});
      if (reconnectTimer) window.clearTimeout(reconnectTimer);
      resizeObserver?.disconnect();
      dataSubscription?.dispose();
      resizeSubscription?.dispose();
      socketRef.current?.close();
      if (sessionRef.current && tokenRef.current) {
        fetch("/api/v1/terminal/sessions/" + sessionRef.current + "/close", {
          method: "POST",
          headers: apiHeaders(tokenRef.current),
          body: "{}",
          keepalive: true
        }).catch(() => {});
      }
      terminal?.dispose();
      terminalRef.current = null;
    };
  }, []);

  function interrupt() {
    const socket = socketRef.current;
    if (socket?.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ type: "input", data: "\u0003" }));
      terminalRef.current?.focus();
    }
  }

  function clearScreen() {
    terminalRef.current?.clear();
    terminalRef.current?.focus();
  }

  return (
    <section className="terminal-panel" aria-label={t.terminal}>
      <div className="terminal-panel-header">
        <div className="terminal-heading"><span aria-hidden="true">›_</span><strong>{t.terminal}</strong></div>
        <span className={"terminal-connection " + (connected ? "online" : "offline")}>
          <i />{connected ? t.terminalConnected : starting ? t.terminalWaiting : t.terminalOffline}
        </span>
      </div>
      <div className="delta-xterm-host" ref={hostRef} onClick={() => terminalRef.current?.focus()} />
      <div className="delta-xterm-toolbar">
        <span className="terminal-input-help">{error || (connected ? "Bash · PTY · WebSocket" : t.terminalBridgeHelp)}</span>
        <div className="delta-xterm-actions">
          <button type="button" className="terminal-stop" onClick={clearScreen} disabled={!connected}>Clear</button>
          <button type="button" className="terminal-stop" onClick={interrupt} disabled={!connected}>{t.terminalStop} · Ctrl+C</button>
        </div>
      </div>
    </section>
  );
}
