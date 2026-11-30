import os
import select
import tempfile
import time
import unittest
from pathlib import Path

from delta_platform.terminal_sessions import PersistentTerminalManager


class PersistentTerminalTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.manager = PersistentTerminalManager(Path(self.temp_dir.name))
        created = self.manager.create_session(cols=90, rows=28)
        self.session = self.manager.get(created["session_id"])

    def tearDown(self):
        self.manager.close_all()
        self.temp_dir.cleanup()

    def read_until(self, marker, timeout=5):
        deadline = time.monotonic() + timeout
        received = bytearray()
        expected = marker.encode()
        while time.monotonic() < deadline:
            ready, _, _ = select.select([self.session.master_fd], [], [], 0.1)
            if not ready:
                continue
            try:
                chunk = os.read(self.session.master_fd, 65536)
            except BlockingIOError:
                continue
            except OSError:
                break
            if not chunk:
                break
            received.extend(chunk)
            if expected in received:
                return received.decode("utf-8", errors="replace")
        self.fail(f"Timed out waiting for PTY marker {marker!r}; received: {received!r}")

    def test_shell_keeps_working_directory_and_environment_between_commands(self):
        self.manager.write(
            self.session,
            'cd /tmp; export DELTA_SESSION_TEST=249; printf "__DELTA_FIRST__%s|%s\\n" "$PWD" "$DELTA_SESSION_TEST"\\n',
        )
        first = self.read_until("__DELTA_FIRST__/tmp|249")
        self.assertIn("__DELTA_FIRST__/tmp|249", first)

        self.manager.write(
            self.session,
            'printf "__DELTA_SECOND__%s|%s\\n" "$PWD" "$DELTA_SESSION_TEST"\\n',
        )
        second = self.read_until("__DELTA_SECOND__/tmp|249")
        self.assertIn("__DELTA_SECOND__/tmp|249", second)

    def test_interactive_program_can_receive_keyboard_input(self):
        self.manager.write(
            self.session,
            'read -r delta_value; printf "__DELTA_INPUT__%s\\n" "$delta_value"\\n',
        )
        self.manager.write(self.session, "typed-from-terminal\\n")
        output = self.read_until("__DELTA_INPUT__typed-from-terminal")
        self.assertIn("__DELTA_INPUT__typed-from-terminal", output)

    def test_terminal_resize_is_applied(self):
        self.manager.resize(self.session, 110, 36)
        import fcntl
        import struct
        import termios

        rows, cols, _, _ = struct.unpack(
            "HHHH", fcntl.ioctl(self.session.master_fd, termios.TIOCGWINSZ, b"\\0" * 8)
        )
        self.assertEqual((cols, rows), (110, 36))

    def test_session_ids_are_independent(self):
        other = self.manager.create_session(cols=80, rows=24)
        other_session = self.manager.get(other["session_id"])
        self.assertNotEqual(self.session.id, other_session.id)
        self.assertNotEqual(self.session.process.pid, other_session.process.pid)


if __name__ == "__main__":
    unittest.main()
