"""Member 1 tests: extraction and birth-date context."""

import unittest
from datetime import date

from src.vaccine_assistant import VaccineAssistant


class SwethaExtractionTests(unittest.TestCase):
    def setUp(self):
        self.bot = VaccineAssistant()

    def test_child_name_and_birth_date_are_extracted(self):
        answer = self.bot.reply("My child is Asha, born 2025-01-01")
        self.assertEqual(self.bot.session.child_name, "Asha")
        self.assertEqual(self.bot.session.birth_date, date(2025, 1, 1))
        self.assertNotEqual(answer, "")

    def test_bad_birth_date_is_rejected(self):
        answer = self.bot.reply("born 2025-99-99")
        self.assertIn("couldn't read", answer)


if __name__ == "__main__":
    unittest.main()
