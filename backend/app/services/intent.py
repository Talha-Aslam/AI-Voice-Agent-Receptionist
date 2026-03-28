from dataclasses import dataclass
from typing import Literal

Intent = Literal["book", "availability", "cancel", "general"]


@dataclass
class IntentResult:
    intent: Intent
    confidence: float


def detect_intent(text: str) -> IntentResult:
    lowered = text.lower()
    if any(k in lowered for k in ["book", "schedule", "appointment", "see doctor"]):
        return IntentResult("book", 0.7)
    if any(k in lowered for k in ["available", "availability", "slot", "time"]):
        return IntentResult("availability", 0.6)
    if any(k in lowered for k in ["cancel", "reschedule", "change"]):
        return IntentResult("cancel", 0.6)
    return IntentResult("general", 0.4)
