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

    def test_proposal_waits_for_explicit_approval(self):
        item = self.manager.propose("printf 'delta-approval-ok\\n'")
        self.assertEqual(item["status"], "pending_approval")
        self.assertEqual(item["output"], "")

    def test_rejection_never_starts_command(self):
        item = self.manager.propose("touch should-not-exist")
        rejected = self.manager.reject(item["id"])
        self.assertEqual(rejected["status"], "rejected")
        self.assertFalse((Path(self.temp_dir.name) / "should-not-exist").exists())

    def test_approved_command_runs_in_a_pty_and_records_output(self):
        item = self.manager.propose("printf 'delta-pty-ok\\n'")
        self.manager.approve(item["id"])
        deadline = time.monotonic() + 5
        state = self.manager.state()["items"][0]
        while state["status"] in {"starting", "running"} and time.monotonic() < deadline:
            time.sleep(0.05)
            state = self.manager.state()["items"][0]
        self.assertEqual(state["status"], "completed")
        self.assertEqual(state["exit_code"], 0)
        self.assertIn("delta-pty-ok", state["output"])
        audit = (Path(self.temp_dir.name) / "terminal-audit.jsonl").read_text()
        self.assertIn('"event": "approved"', audit)
        self.assertIn('"event": "finished"', audit)

    def test_system_destructive_commands_are_blocked(self):
        with self.assertRaises(ValueError):
            self.manager.propose("rm -rf /")
        with self.assertRaises(ValueError):
            self.manager.propose("shutdown now")

    def test_command_size_is_bounded(self):
        with self.assertRaises(ValueError):
            self.manager.propose("x" * 4001)


if __name__ == "__main__":
    unittest.main()
