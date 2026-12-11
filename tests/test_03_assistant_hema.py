"""Member 3 tests: confirmation and validation."""

import unittest
from datetime import date

from importlib import import_module

VaccineAssistant = import_module("src.05_vaccine_assistant_combined").VaccineAssistant


class HemalathaDialogueTests(unittest.TestCase):
    def setUp(self):
        self.bot = VaccineAssistant()
        self.bot.session.birth_date = date(2025, 1, 1)
        self.bot.session.child_name = "Asha"

    def test_record_requires_confirmation(self):
        answer = self.bot.reply("DTaP dose 1 on 2025-03-02")
        self.assertIn("replying yes", answer)
        self.assertFalse(self.bot.session.doses)
        self.bot.reply("yes")
        self.assertEqual(self.bot.session.doses[("DTaP", "1")], date(2025, 3, 2))

    def test_unknown_vaccine_is_rejected(self):
        self.assertIn("isn't in this sample schedule", self.bot.reply("MMR dose 1 on 2025-03-01"))

    def test_mock_service_failure_preserves_pending_change_for_retry(self):
        self.bot.reply("DTaP dose 1 on 2025-03-02")
        self.bot.service.fail_next_write = True
        answer = self.bot.reply("yes")
        self.assertIn("No dose was saved", answer)
        self.assertFalse(self.bot.session.doses)
        self.bot.reply("yes")
        self.assertEqual(self.bot.session.doses[("DTaP", "1")], date(2025, 3, 2))


if __name__ == "__main__":
    unittest.main()
