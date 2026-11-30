import threading
import unittest
from unittest.mock import patch

from fastapi import HTTPException

from delta_platform.command_approvals import CommandProposalRegistry
from delta_platform import api
from delta_platform.api import (
    ChatRequest,
    CommandApprovalRequest,
    CommandProposalActionRequest,
    approve_command,
    local_chat,
    reject_command,
)
from delta_platform.terminal import execute_command


class CommandProposalRegistryTests(unittest.TestCase):
    def test_proposal_is_consumed_only_once(self):
        registry = CommandProposalRegistry()
        proposal = registry.create({
            "recognized": True,
            "intent": "list_files",
            "command": "ls -la",
            "description": "List files",
            "confidence": 0.9,
        })
        stored = registry.consume(proposal["id"])
        self.assertEqual(stored["command"], "ls -la")
        self.assertIsNone(registry.consume(proposal["id"]))

    def test_expired_proposal_cannot_be_consumed(self):
        registry = CommandProposalRegistry(ttl_seconds=0)
        proposal = registry.create({
            "recognized": True,
            "intent": "show_directory",
            "command": "pwd",
            "description": "Show path",
            "confidence": 0.9,
        })
        self.assertIsNone(registry.consume(proposal["id"]))


class ChatCommandRoutingTests(unittest.TestCase):
    def test_chat_returns_approval_card_for_trained_arabic_command(self):
        response = local_chat(ChatRequest(message="اعرض الملفات الموجودة في المجلد الحالي"))
        self.assertEqual(response["mode"], "command-proposal")
        proposal = response["command_proposal"]
        self.assertEqual(proposal["intent"], "list_files")
        self.assertEqual(proposal["command"], "ls -la")
        self.assertTrue(proposal["id"])
        api.command_proposals.discard(proposal["id"])

    def test_non_command_chat_still_uses_local_knowledge(self):
        expected = [{"id": "doc-1", "title": "Local knowledge", "content": "Stored locally"}]
        with patch.object(api.knowledge_store, "search", return_value=expected):
            response = local_chat(ChatRequest(message="اشرح مفهوم أمن المعلومات"))
        self.assertEqual(response["mode"], "local-retrieval")
        self.assertEqual(response["sources"], expected)
        self.assertNotIn("command_proposal", response)

    def test_approval_writes_only_the_fixed_catalogue_command_to_attached_pty(self):
        classification = api.command_intent_model.classify("اعرض الملفات الموجودة")
        proposal = api.command_proposals.create(classification)
        session = type("Session", (), {"attached": True, "lock": threading.RLock()})()
        payload = CommandApprovalRequest(proposal_id=proposal["id"], session_id="a" * 32)
        with patch.object(api.terminal_sessions, "get", return_value=session), patch.object(
            api.terminal_sessions, "write"
        ) as write:
            result = approve_command(payload)
            write.assert_called_once_with(session, "ls -la\\n")
            self.assertTrue(result["accepted"])
            self.assertEqual(result["command"], "ls -la")
            with self.assertRaises(HTTPException) as caught:
                approve_command(payload)
            self.assertEqual(caught.exception.status_code, 410)

    def test_approval_requires_an_attached_terminal(self):
        classification = api.command_intent_model.classify("اعرض الملفات")
        proposal = api.command_proposals.create(classification)
        session = type("Session", (), {"attached": False, "lock": threading.RLock()})()
        payload = CommandApprovalRequest(proposal_id=proposal["id"], session_id="b" * 32)
        with patch.object(api.terminal_sessions, "get", return_value=session):
            with self.assertRaises(HTTPException) as caught:
                approve_command(payload)
        self.assertEqual(caught.exception.status_code, 409)
        api.command_proposals.discard(proposal["id"])

    def test_rejection_discards_proposal(self):
        classification = api.command_intent_model.classify("اعرض الملفات")
        proposal = api.command_proposals.create(classification)
        result = reject_command(CommandProposalActionRequest(proposal_id=proposal["id"]))
        self.assertTrue(result["rejected"])
        self.assertFalse(api.command_proposals.discard(proposal["id"]))

    def test_legacy_direct_execution_endpoint_is_disabled(self):
        with self.assertRaises(HTTPException) as caught:
            execute_command()
        self.assertEqual(caught.exception.status_code, 410)


if __name__ == "__main__":
    unittest.main()
