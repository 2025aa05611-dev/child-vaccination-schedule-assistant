"""Member 2 tests: due-dose and history validation."""

import unittest
from datetime import date

from importlib import import_module

VaccineAssistant = import_module("src.05_vaccine_assistant_combined").VaccineAssistant


class TejaswiScheduleTests(unittest.TestCase):
    def setUp(self):
        self.bot = VaccineAssistant()
        self.bot.session.birth_date = date(2025, 1, 1)

    def test_due_calculation(self):
        self.assertTrue(any(item["name"] == "DTaP" and item["dose"] == "1" for item in self.bot.due(date(2025, 3, 10))))

    def test_later_dose_requires_previous_dose(self):
        answer = self.bot.reply("DTaP dose 2 on 2025-05-10")
        self.assertIn("Please record DTaP dose 1", answer)

    def test_correction_recalculates_next_dose_eligibility(self):
        self.bot.session.doses[("DTaP", "1")] = date(2025, 5, 1)
        self.bot.reply("DTaP dose 1 on 2025-06-10")
        self.bot.reply("yes")
        self.assertNotIn("2", [item["dose"] for item in self.bot.due(date(2025, 6, 30)) if item["name"] == "DTaP"])
        self.assertIn("2", [item["dose"] for item in self.bot.due(date(2025, 7, 8)) if item["name"] == "DTaP"])


if __name__ == "__main__":
    unittest.main()
