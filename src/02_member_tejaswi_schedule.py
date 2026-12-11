"""Member 2 - Chakka Sri Tejaswi: due-dose and schedule validation."""

from datetime import date, timedelta
from typing import Any


class ScheduleMixin:
    def due(self, as_of: date | None = None) -> list[dict[str, Any]]:
        if not self.session.birth_date:
            return []
        day = as_of or date.today()
        due = []
        for item in self.schedule["vaccines"]:
            key = (item["name"], item["dose"])
            if int(item["dose"]) > 1 and (item["name"], str(int(item["dose"]) - 1)) not in self.session.doses:
                continue
            if key not in self.session.doses and day >= self._eligible_date(item):
                due.append(item)
        return due

    def _eligible_date(self, item: dict[str, Any]) -> date:
        assert self.session.birth_date is not None
        dates = [self.session.birth_date + timedelta(days=item["due_age_days"])]
        dose_number = int(item["dose"])
        if dose_number > 1:
            previous = self.session.doses.get((item["name"], str(dose_number - 1)))
            if previous:
                dates.append(previous + timedelta(days=item.get("min_interval_from_previous_days", 0)))
        return max(dates)

    def _history_problem(self) -> str | None:
        for item in self.schedule["vaccines"]:
            key = (item["name"], item["dose"])
            recorded = self.session.doses.get(key)
            if recorded is None:
                continue
            if int(item["dose"]) > 1 and (item["name"], str(int(item["dose"]) - 1)) not in self.session.doses:
                return f"{item['name']} dose {item['dose']} is missing its previous dose"
            eligible = self._eligible_date(item)
            if recorded < eligible:
                return f"{item['name']} dose {item['dose']} was recorded before {eligible.isoformat()}"
        return None
