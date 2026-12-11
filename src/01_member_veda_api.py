"""Member 4 - Venna Veda Rishika: public API, summary, and terminal chat."""

import json
from typing import Any


class PublicApiMixin:
    def reply(self, text: str) -> str:
        parsed = self._extract(text)
        parsed["text"] = text
        answer = self._apply(parsed)
        self.session.transcript.append({"user": text, "assistant": answer})
        return answer

    def summary(self) -> dict[str, Any]:
        return {
            "child": self.session.child_name,
            "birth_date": self.session.birth_date.isoformat() if self.session.birth_date else None,
            "recorded_doses": [{"vaccine": name, "dose": dose, "date": administered.isoformat()} for (name, dose), administered in sorted(self.session.doses.items())],
            "currently_due": [f"{item['name']} dose {item['dose']}" for item in self.due()],
            "schedule": self.schedule["schedule_name"],
        }


def chat(assistant_class: type) -> None:
    assistant = assistant_class()
    print(assistant.schedule["notice"])
    print("Assistant ready. Type 'quit' to end.")
    while True:
        message = input("You: ").strip()
        if message.lower() in {"quit", "exit"}:
            print("Session summary:", json.dumps(assistant.summary(), indent=2))
            break
        print("Assistant:", assistant.reply(message))
