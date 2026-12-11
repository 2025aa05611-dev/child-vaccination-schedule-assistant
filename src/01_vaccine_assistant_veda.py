"""Group 148 conversational assistant using a clearly synthetic schedule."""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from datetime import date, datetime
import json
from pathlib import Path
import re
from typing import Any

prefix = f"{__package__}." if __package__ else ""
MockHistoryService = import_module(prefix + "03_mock_service_hema").MockHistoryService

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE_PATH = ROOT / "data" / "02_sample_schedule_tejaswi.json"


@dataclass
class Session:
    child_name: str | None = None
    birth_date: date | None = None
    doses: dict[tuple[str, str], date] = field(default_factory=dict)
    pending: dict[str, Any] | None = None
    focused_dose: tuple[str, str] | None = None
    transcript: list[dict[str, str]] = field(default_factory=list)


class VaccineAssistant:
    """Rule-based dialogue manager and mock record service."""

    def __init__(self, schedule_path: Path = SCHEDULE_PATH, service: MockHistoryService | None = None):
        self.schedule = json.loads(schedule_path.read_text())
        self.session = Session()
        self.service = service or MockHistoryService()

    @staticmethod
    def _parse_date(value: str) -> date | None:
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(value.strip(), fmt).date()
            except ValueError:
                pass
        return None

    def _extract(self, text: str) -> dict[str, Any]:
        result: dict[str, Any] = {}
        name = re.search(r"(?:child(?:'s)? name is|child is|name is)\s+([A-Za-z][A-Za-z -]*)", text, re.I)
        if name:
            result["child_name"] = name.group(1).strip().rstrip(".,")
        birth = re.search(r"(?:born|birth(?:day)?|dob)\s*(?:is|:)?\s*(\d{4}-\d\d-\d\d|\d\d[-/]\d\d[-/]\d{4})", text, re.I)
        if birth:
            result["birth_date"] = self._parse_date(birth.group(1))
            result["birth_raw"] = birth.group(1)
        dose = re.search(r"\b(HepB|DTaP|IPV|Hib|PCV|Rotavirus)\s*(?:dose\s*)?(\d+)\s*(?:on|date(?:d)?\s*(?:is|:)?|=)\s*(\d{4}-\d\d-\d\d|\d\d[-/]\d\d[-/]\d{4})", text, re.I)
        if dose:
            result["vaccine"] = next((x["name"] for x in self.schedule["vaccines"] if x["name"].lower() == dose.group(1).lower()), dose.group(1))
            result["dose"] = dose.group(2)
            result["dose_date"] = self._parse_date(dose.group(3))
            result["dose_raw"] = dose.group(3)
        else:
            unsupported = re.search(r"\b([A-Za-z][A-Za-z0-9]*)\s*(?:dose\s*)?(\d+)\s*(?:on|date(?:d)?\s*(?:is|:)?|=)\s*(\d{4}-\d\d-\d\d|\d\d[-/]\d\d[-/]\d{4})", text, re.I)
            if unsupported:
                result["vaccine"] = unsupported.group(1)
                result["dose"] = unsupported.group(2)
                result["dose_date"] = self._parse_date(unsupported.group(3))
                result["dose_raw"] = unsupported.group(3)
        if "vaccine" not in result and self.session.focused_dose:
            correction = re.search(r"(?:change|correct|make)\s+(?:the\s+date\s+|it\s+)?(?:to\s+)?(\d{4}-\d\d-\d\d|\d\d[-/]\d\d[-/]\d{4})(?:\s+instead)?", text, re.I)
            if correction:
                result["vaccine"], result["dose"] = self.session.focused_dose
                result["dose_date"] = self._parse_date(correction.group(1))
                result["dose_raw"] = correction.group(1)
        return result


def chat() -> None:
    assistant = VaccineAssistant()
    print(assistant.schedule["notice"])
    print("Assistant ready. Type 'quit' to end.")
    while True:
        message = input("You: ").strip()
        if message.lower() in {"quit", "exit"}:
            print("Session summary:", json.dumps(assistant.summary(), indent=2))
            break
        print("Assistant:", assistant.reply(message))


if __name__ == "__main__":
    chat()
