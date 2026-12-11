"""Member 1 tests: extraction and birth-date context."""

import unittest
from datetime import date

from importlib import import_module

VaccineAssistant = import_module("src.05_vaccine_assistant_combined").VaccineAssistant


class SwethaExtractionTests(unittest.TestCase):
    def setUp(self):
        self.bot = VaccineAssistant()

    def test_child_name_and_birth_date_are_extracted(self):
        for message, name, birth in [
            ("My child is Asha, born 2025-01-01", "Asha", date(2025, 1, 1)),
            ("child name dolly born 2026-03-01", "dolly", date(2026, 3, 1)),
            ("Dolly was born on 2026-03-01", "Dolly", date(2026, 3, 1)),
            ("My daughter is named Dolly, DOB: 2026-03-01", "Dolly", date(2026, 3, 1)),
            ("Name: Dolly, date of birth: 01/03/2026", "Dolly", date(2026, 3, 1)),
            ("She was born on 2026-03-01", None, date(2026, 3, 1)),
        ]:
            with self.subTest(message=message):
                bot = VaccineAssistant()
                answer = bot.reply(message)
                self.assertEqual(bot.session.child_name, name)
                self.assertEqual(bot.session.birth_date, birth)
                self.assertNotEqual(answer, "")

    def test_bad_birth_date_is_rejected(self):
        answer = self.bot.reply("born 2025-99-99")
        self.assertIn("couldn't read", answer)


if __name__ == "__main__":
    unittest.main()
