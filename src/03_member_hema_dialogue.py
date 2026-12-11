"""Member 3 - Nersu Hemalatha: dialogue validation and confirmation."""

from importlib import import_module
from datetime import date
import re
from typing import Any

prefix = f"{__package__}." if __package__ else ""
MockServiceError = import_module(prefix + "03_mock_service_hema").MockServiceError


class DialogueMixin:
    def _apply(self, data: dict[str, Any]) -> str:
        if re.search(r"\b(yes|confirm)\b", data.get("text", ""), re.I) and self.session.pending:
            key, administered = self.session.pending["key"], self.session.pending["date"]
            try:
                self.service.save_dose(self.session.doses, key, administered)
            except MockServiceError:
                return "The mock history service is unavailable. No dose was saved. Reply yes to retry or no to cancel."
            self.session.pending = None
            return f"Recorded {key[0]} dose {key[1]} on {administered.isoformat()} for {self.session.child_name or 'the child'}."
        if re.search(r"\b(no|cancel)\b", data.get("text", ""), re.I) and self.session.pending:
            self.session.pending = None
            return "Cancelled. The vaccination history is unchanged."
        if re.search(r"\b(change|correct|make)\s+it\b", data.get("text", ""), re.I) and not self.session.focused_dose:
            return "Which vaccine and dose do you want to correct? Include its name, dose number, and new date."
        if data.get("child_name"):
            self.session.child_name = data["child_name"]
        if "birth_date" in data:
            if data["birth_date"] is None:
                return f"I couldn't read birth date '{data.get('birth_raw')}'. Use YYYY-MM-DD."
            if data["birth_date"] > date.today():
                return "Birth date cannot be in the future. Please correct it using YYYY-MM-DD."
            previous_birth_date = self.session.birth_date
            self.session.birth_date = data["birth_date"]
            problem = self._history_problem()
            if problem:
                self.session.birth_date = previous_birth_date
                return f"That birth date conflicts with the recorded history: {problem}. The birth date is unchanged."
        if data.get("vaccine"):
            name, dose, administered = data["vaccine"], data["dose"], data["dose_date"]
            if administered is None:
                return "I couldn't read that dose date. Use YYYY-MM-DD."
            matches = [x for x in self.schedule["vaccines"] if x["name"].lower() == name.lower() and x["dose"] == dose]
            if not matches:
                return f"{name} dose {dose} isn't in this sample schedule. I haven't changed the record."
            name = matches[0]["name"]
            if not self.session.birth_date:
                return "Please provide the child's birth date before recording a dose."
            if int(dose) > 1 and (name, str(int(dose) - 1)) not in self.session.doses:
                return f"Please record {name} dose {int(dose) - 1} before dose {dose}."
            if administered < self.session.birth_date or administered > date.today():
                return "Dose date must be on or after birth and not in the future. Please correct it."
            eligible = self._eligible_date(matches[0])
            if administered < eligible:
                return f"{name} dose {dose} cannot be recorded before {eligible.isoformat()} under this sample schedule."
            old = self.session.doses.get((name, dose))
            self.session.doses[(name, dose)] = administered
            problem = self._history_problem()
            if old is None:
                del self.session.doses[(name, dose)]
            else:
                self.session.doses[(name, dose)] = old
            if problem:
                return f"That date conflicts with the recorded history: {problem}. The history is unchanged."
            self.session.pending = {"key": (name, dose), "date": administered}
            self.session.focused_dose = (name, dose)
            prefix = f"This will correct {name} dose {dose} from {old.isoformat()} to {administered.isoformat()}. " if old else ""
            return prefix + f"Please confirm recording {name} dose {dose} on {administered.isoformat()} by replying yes."
        if not self.session.birth_date:
            return "I can help check the sample schedule. Please provide the child's birth date, for example 'born 2025-01-15'."
        if re.search(r"\b(due|next|schedule|check|status)\b", data.get("text", ""), re.I):
            due = self.due()
            if not due:
                return "No unrecorded doses are due yet according to this synthetic sample schedule."
            details = [f"{item['name']} dose {item['dose']} (due from {self._eligible_date(item).isoformat()})" for item in due]
            return "According to the synthetic sample schedule, currently due: " + "; ".join(details) + "."
        return "Tell me a dose to record, such as 'DTaP dose 1 on 2025-03-16', or ask which doses are due."
