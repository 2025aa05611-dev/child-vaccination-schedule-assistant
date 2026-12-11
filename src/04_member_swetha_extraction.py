"""Member 1 - Pudur Swetha: session state and message extraction."""

from dataclasses import dataclass, field
from datetime import date, datetime
import re
from typing import Any


@dataclass
class Session:
    child_name: str | None = None
    birth_date: date | None = None
    doses: dict[tuple[str, str], date] = field(default_factory=dict)
    pending: dict[str, Any] | None = None
    focused_dose: tuple[str, str] | None = None
    transcript: list[dict[str, str]] = field(default_factory=list)


class ExtractionMixin:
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
        text = text.replace("’", "'")
        birth = re.search(r"\b(?:born|date of birth|birth(?:day)?|dob)\s*(?:on|is|:)?\s*(\d{4}-\d\d-\d\d|\d\d[-/]\d\d[-/]\d{4})", text, re.I)
        name_context = text
        if birth:
            # Remove the birth-date clause so "was born" cannot become part of a name.
            before_birth = re.sub(r"\s+(?:and\s+)?(?:was|is|and)\s*$", "", text[:birth.start()], flags=re.I)
            name_context = before_birth + ", " + text[birth.end():]

        word = r"[^\W\d_]+(?:[-'][^\W\d_]+)*"
        name = re.search(
            rf"\b(?:(?:child|daughter|son|baby)(?:'s)?\s+name(?:\s+is)?|"
            rf"(?:child|daughter|son|baby)\s+(?:is(?:\s+(?:named|called))?|named|called)|"
            rf"name\s+is|name(?=\s*:))\s*:?\s+({word}(?:\s+(?!and\b){word})*)",
            name_context, re.I,
        )
        if name:
            result["child_name"] = name.group(1)
        elif birth:
            # Also accept a single given name introducing a birth date, e.g. "Dolly was born on ...".
            candidate = before_birth.strip(" ,")
            if re.fullmatch(word, candidate) and candidate.lower() not in {"i", "she", "he", "it", "baby", "child"}:
                result["child_name"] = candidate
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
