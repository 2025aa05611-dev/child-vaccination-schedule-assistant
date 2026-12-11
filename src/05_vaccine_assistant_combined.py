"""Combined entry point assembled from all four member-owned modules."""

from __future__ import annotations

import json
from importlib import import_module
from pathlib import Path

prefix = f"{__package__}." if __package__ else ""
service = import_module(prefix + "03_mock_service_hema")
extraction = import_module(prefix + "04_member_swetha_extraction")
schedule = import_module(prefix + "02_member_tejaswi_schedule")
dialogue = import_module(prefix + "03_member_hema_dialogue")
public_api = import_module(prefix + "01_member_veda_api")

MockHistoryService = service.MockHistoryService
MockServiceError = service.MockServiceError
ExtractionMixin = extraction.ExtractionMixin
Session = extraction.Session
ScheduleMixin = schedule.ScheduleMixin
DialogueMixin = dialogue.DialogueMixin
PublicApiMixin = public_api.PublicApiMixin
member_chat = public_api.chat


ROOT = Path(__file__).resolve().parents[1]
SCHEDULE_PATH = ROOT / "data" / "02_sample_schedule_tejaswi.json"


class VaccineAssistant(ExtractionMixin, ScheduleMixin, DialogueMixin, PublicApiMixin):
    def __init__(self, schedule_path: Path = SCHEDULE_PATH, service: MockHistoryService | None = None):
        self.schedule = json.loads(schedule_path.read_text())
        self.session = Session()
        self.service = service or MockHistoryService()


def chat() -> None:
    member_chat(VaccineAssistant)


if __name__ == "__main__":
    chat()
