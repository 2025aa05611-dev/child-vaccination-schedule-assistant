"""Member 4 tests: corrections, reply API, and summary."""

import unittest
from datetime import date

from importlib import import_module

VaccineAssistant = import_module("src.05_vaccine_assistant_combined").VaccineAssistant


class VedaApiTests(unittest.TestCase):
    def setUp(self):
        self.bot = VaccineAssistant()
        self.bot.session.birth_date = date(2025, 1, 1)
        self.bot.session.child_name = "Asha"

    def test_contextual_correction_uses_previous_dose(self):
        self.bot.reply("DTaP dose 1 on 2025-03-02")
        self.bot.reply("yes")
        answer = self.bot.reply("change it to 2025-03-05 instead")
        self.assertIn("from 2025-03-02 to 2025-03-05", answer)
        self.bot.reply("yes")
        self.assertEqual(self.bot.session.doses[("DTaP", "1")], date(2025, 3, 5))

    def test_ambiguous_correction_asks_for_dose(self):
        answer = self.bot.reply("change it")
        self.assertIn("Which vaccine and dose", answer)

    def test_summary_reports_child_and_recorded_doses(self):
        self.bot.reply("DTaP dose 1 on 2025-03-02")
        self.bot.reply("yes")
        summary = self.bot.summary()
        self.assertEqual(summary["child"], "Asha")
        self.assertEqual(summary["recorded_doses"][0]["dose"], "1")


if __name__ == "__main__":
    unittest.main()
