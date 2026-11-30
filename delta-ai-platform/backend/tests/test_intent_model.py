import unittest

from delta_platform.intent_model import CommandIntentModel


class CommandIntentModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = CommandIntentModel.from_file()

    def test_dataset_trains_four_intents(self):
        info = self.model.model_info()
        self.assertEqual(info["intent_count"], 4)
        self.assertGreaterEqual(info["training_examples"], 30)
        self.assertGreater(info["vocabulary_size"], 20)

    def test_arabic_file_request_maps_to_read_only_command(self):
        result = self.model.classify("اعرض الملفات الموجودة في المجلد الحالي")
        self.assertTrue(result["recognized"])
        self.assertEqual(result["intent"], "list_files")
        self.assertEqual(result["command"], "ls -la")
        self.assertEqual(result["safety"], "read-only")

    def test_arabic_typo_and_colloquial_file_requests_map_to_ls(self):
        for text in ("أعرض الملفات الموجدة", "شنو الملفات الموجودة هنا", "وريني الملفات"):
            with self.subTest(text=text):
                result = self.model.classify(text)
                self.assertTrue(result["recognized"])
                self.assertEqual(result["intent"], "list_files")
                self.assertEqual(result["command"], "ls -la")

    def test_english_directory_request_maps_to_pwd(self):
        result = self.model.classify("show me the current working directory")
        self.assertTrue(result["recognized"])
        self.assertEqual(result["intent"], "show_directory")
        self.assertEqual(result["command"], "pwd")

    def test_user_request_maps_to_whoami(self):
        result = self.model.classify("اعرض اسم المستخدم الحالي")
        self.assertTrue(result["recognized"])
        self.assertEqual(result["command"], "whoami")

    def test_disk_request_maps_to_df(self):
        result = self.model.classify("كم مساحة التخزين المتاحة")
        self.assertTrue(result["recognized"])
        self.assertEqual(result["command"], "df -h .")

    def test_unrelated_request_does_not_propose_a_command(self):
        result = self.model.classify("اكتب لي قصيدة عن البحر")
        self.assertFalse(result["recognized"])
        self.assertIsNone(result["command"])
        self.assertEqual(result["safety"], "no-command")

    def test_empty_request_does_not_propose_a_command(self):
        result = self.model.classify("   ")
        self.assertFalse(result["recognized"])
        self.assertIsNone(result["command"])


if __name__ == "__main__":
    unittest.main()
