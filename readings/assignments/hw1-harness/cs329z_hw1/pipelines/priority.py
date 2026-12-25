"""Single-call email priority classification pipeline."""

from __future__ import annotations

import json
import re
from typing import Any

from cs329z_hw1.types import Email, LMCallable


_CATEGORIES = ("urgent", "normal", "ignore")
_CATEGORY_RE = re.compile(r"\b(urgent|normal|ignore)\b", re.IGNORECASE)
_FIELD_RE = re.compile(
    r"\b(?:category|label|priority)\s*[:=\-]\s*['\"]?"
    r"(urgent|normal|ignore)\b",
    re.IGNORECASE,
)

_SYSTEM_PROMPT = """You classify one email for its recipient. Return exactly two lines:
CATEGORY: urgent, normal, or ignore
REASON: one concise sentence

Judge from the recipient's point of view and at the time the email was sent.
urgent requires both a request for action (or a live problem the recipient owns)
and a deadline today, the next working day, or within two working days.
normal is legitimate mail for this recipient or a small group without that near
deadline, including status updates, ordinary questions, reviews, scheduling, and
personal notes. Administrative contact changes such as a new e-mail address are
normal. Routine logistics and seating/schedule coordination are normal even when
they ask for a response. Words such as ASAP without a concrete near-term date
are not, by themselves, an urgent deadline. ignore is advertising, newsletters, mass announcements, or
automated mail that asks nothing of this recipient.

Do not let words such as URGENT or act now decide the label by themselves. A
mass mailing remains ignore, and an automated request can be normal or urgent
depending on its deadline. Do not include any other category name in the
CATEGORY line."""


def _email_prompt(email: Email) -> str:
    """Render the email without mutating the caller's dictionary."""

    recipients = ", ".join(str(address) for address in email.get("to", []))
    return (
        "Classify this email.\n"
        f"Date: {email.get('date', '')}\n"
        f"From: {email.get('from', '')}\n"
        f"To: {recipients}\n"
        f"Subject: {email.get('subject', '')}\n"
        "Body:\n"
        f"{email.get('body', '')}"
    )


def _json_category(reply: str) -> tuple[str | None, str | None]:
    """Read a JSON object when the model chose to return one."""

    candidate = reply.strip()
    if candidate.startswith("```") and candidate.endswith("```"):
        candidate = candidate.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    try:
        value: Any = json.loads(candidate)
    except (TypeError, json.JSONDecodeError):
        return None, None
    if not isinstance(value, dict):
        return None, None
    raw_category = value.get("category", value.get("label", value.get("priority")))
    category = str(raw_category).strip().lower() if raw_category is not None else None
    if category not in _CATEGORIES:
        return None, None
    raw_reason = value.get("reason", value.get("why"))
    reason = str(raw_reason).strip() if raw_reason is not None else None
    return category, reason or None


def _parse_reply(reply: str) -> tuple[str, str]:
    """Return a safe category and a non-empty explanation from model text."""

    text = reply.strip() if isinstance(reply, str) else ""
    category, structured_reason = _json_category(text)
    if category is None:
        field_match = _FIELD_RE.search(text)
        if field_match:
            category = field_match.group(1).lower()
        else:
            labels = _CATEGORY_RE.findall(text)
            # A plain answer such as ``urgent`` is common. If the model names
            # several labels, retain the first one rather than guessing from
            # punctuation or from the email itself; the prompt asks it not to.
            category = labels[0].lower() if labels else "unknown"

    reason = structured_reason or text
    if not reason:
        reason = "The model did not provide a reason."
    return category, reason


def classify_priority(email: Email, lm: LMCallable) -> dict[str, str]:
    """Classify ``email`` with exactly one model call and never raise."""

    try:
        reply = lm(
            [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _email_prompt(email)},
            ]
        )
    except Exception as exc:
        # The adapter contract is total: a provider error must not escape as a
        # pipeline exception, and it must not trigger a paid retry.
        partial = getattr(exc, "text", "")
        reply = partial if isinstance(partial, str) else ""

    category, reason = _parse_reply(reply)
    return {"category": category, "reason": reason}
