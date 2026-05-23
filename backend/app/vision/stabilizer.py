from dataclasses import dataclass
from time import monotonic


@dataclass
class DetectionDecision:
    state: str
    confirmed_violation: bool
    alarm_allowed: bool


class DetectionStabilizer:
    def __init__(self, violation_frames: int, safe_frames: int, cooldown_seconds: int) -> None:
        self.violation_frames = max(1, violation_frames)
        self.safe_frames = max(1, safe_frames)
        self.cooldown_seconds = max(0, cooldown_seconds)
        self._violation_count = 0
        self._safe_count = 0
        self._state = "safe"
        self._last_alarm_at: float | None = None

    def update(self, status_apd: str, now: float | None = None) -> DetectionDecision:
        now = monotonic() if now is None else now
        is_violation = status_apd != "complete"

        if is_violation:
            self._violation_count += 1
            self._safe_count = 0
        else:
            self._safe_count += 1
            self._violation_count = 0

        confirmed_violation = False
        alarm_allowed = False

        if self._violation_count >= self.violation_frames:
            confirmed_violation = self._state != "violation"
            self._state = "violation"
            if self._last_alarm_at is None or now - self._last_alarm_at >= self.cooldown_seconds:
                alarm_allowed = True
                self._last_alarm_at = now

        if self._safe_count >= self.safe_frames:
            self._state = "safe"

        return DetectionDecision(
            state=self._state,
            confirmed_violation=confirmed_violation,
            alarm_allowed=alarm_allowed,
        )


def classify_apd(helmet_detected: bool, vest_detected: bool) -> tuple[str, str | None, str | None]:
    if helmet_detected and vest_detected:
        return "complete", None, None
    if not helmet_detected and not vest_detected:
        return "missing_both", "missing_both", "high"
    if not helmet_detected:
        return "no_helmet", "no_helmet", "medium"
    return "no_vest", "no_vest", "medium"
