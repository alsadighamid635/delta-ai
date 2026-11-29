import tempfile
import unittest
from pathlib import Path

from delta_platform.store import KnowledgeStore


class KnowledgeStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = KnowledgeStore(Path(self.temp_dir.name) / "test.sqlite3")
        self.store.initialize()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_search_document(self):
        identifier = self.store.add_document(
            "Network scanning basics",
            "Nmap can discover hosts and identify open network ports.",
            "local test fixture",
        )
        results = self.store.search("Nmap network ports")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], identifier)
        self.assertEqual(results[0]["source"], "local test fixture")

    def test_count_documents_tracks_insertions_and_updates(self):
        self.assertEqual(self.store.count_documents(), 0)
        self.store.add_document("First", "Local security note", document_id="stable-id")
        self.assertEqual(self.store.count_documents(), 1)
        self.store.add_document("Updated", "Updated security note", document_id="stable-id")
        self.assertEqual(self.store.count_documents(), 1)

    def test_query_is_treated_as_terms_not_fts_syntax(self):
        self.store.add_document("Web security", "SQL injection prevention basics.")
        results = self.store.search('" OR * :')
        self.assertEqual(results, [])

    def test_empty_document_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.add_document(" ", "content")

    def test_result_limit_is_bounded(self):
        for number in range(25):
            self.store.add_document(f"Security note {number}", "network security")
        self.assertLessEqual(len(self.store.search("network", limit=500)), 20)


if __name__ == "__main__":
    unittest.main()
