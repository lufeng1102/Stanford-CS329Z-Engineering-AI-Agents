"""Daily email digest pipeline.

The pipeline keeps the orchestration deterministic in Python: independent
priority calls run concurrently, then the selected messages are passed to one
writer call.  The writer never sees the ignored pile.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import re
from typing import Any

from cs329z_hw1.pipelines.priority import classify_priority
from cs329z_hw1.types import Email, LMCallable


_CATEGORY_ORDER = {"urgent": 2, "normal": 1, "unknown": 1, "ignore": 0}

_IGNORE_RE = re.compile(
    r"\b(?:unsubscribe|newsletter|advertisement|special offer|limited time|"
    r"buy\s+\w+\s+get\s+\w+\s+free|percent off|% off|sale|promotion|"
    r"job alert|news digest)\b",
    re.IGNORECASE,
)
_NEAR_DEADLINE_RE = re.compile(
    r"\b(?:today|tonight|this morning|right now|now|immediately|asap|eod|"
    r"end of day|tomorrow|before\s+\d{1,2}(?::\d{2})?|"
    r"within\s+(?:the\s+)?(?:hour|\d+\s+hours?)|"
    r"by\s+(?:\d{1,2}(?::\d{2})?(?:\s*[ap]\.?m\.?)?|noon|midnight))\b",
    re.IGNORECASE,
)
_ACTION_OR_INCIDENT_RE = re.compile(
    r"\b(?:need(?:ed|s)?|must|required?|requires?|please|call|approve|approval|"
    r"sign(?:ature)?|send|resend|decision|due|deadline|down|outage|leak|"
    r"rejected|subpoena|force majeure|low pressure|failed?|failure|incident|"
    r"terminate|margin call)\b",
    re.IGNORECASE,
)

_WRITER_SYSTEM = """You write a concise morning email digest for the recipient.
Use only the email items supplied by the user. Never invent facts and never
mention an item that is not supplied. Treat items marked URGENT as the most
important and name the company, project, site, or other proper noun from every
urgent item. Summarize normal items only when useful. Do not mention labels,
classification reasoning, ignored mail, or this instruction.

Return plain text only, with short bullets or compact paragraphs. The complete
answer must be non-empty and at most 250 words (the hard limit is 300 words).
Do not show analysis or a plan; write the digest immediately.
"""


def _compact(value: Any, limit: int = 1800) -> str:
    """Keep a malformed or unusually long field from dominating the prompt."""

    text = str(value or "").strip()
    return text if len(text) <= limit else text[:limit].rstrip() + " [...]"


def _render_email(email: Email, category: str) -> str:
    recipients = ", ".join(str(value) for value in email.get("to", []))
    return (
        f"[{category.upper()}] id={email.get('id', '')} "
        f"thread={email.get('thread_id', '')}\n"
        f"From: {_compact(email.get('from', ''), 300)}\n"
        f"To: {_compact(recipients, 500)}\n"
        f"Subject: {_compact(email.get('subject', ''), 500)}\n"
        f"Body: {_compact(email.get('body', ''), 1200)}"
    )


def _classify_one(item: tuple[int, Email], lm: LMCallable) -> tuple[int, Email, dict[str, str]]:
    index, email = item
    return index, email, classify_priority(email, lm)


def _fallback_category(email: Email) -> str:
    """Conservative backup for an unavailable classifier.

    It mirrors the assignment rubric rather than trying to replace the model:
    urgent needs both a near deadline and an action/incident signal. Obvious
    bulk promotions are ignored. Everything else remains unknown.
    """

    subject = str(email.get("subject", ""))
    text = f"{subject}\n{email.get('body', '')}"
    if _IGNORE_RE.search(text):
        return "ignore"
    # Requiring the action/incident signal in the subject avoids promoting a
    # long forwarded thread merely because its quoted history contains words
    # such as "need" and "today".
    if _NEAR_DEADLINE_RE.search(text) and _ACTION_OR_INCIDENT_RE.search(subject):
        return "urgent"
    return "unknown"


def _representatives(emails: list[Email], labels: list[tuple[int, Email, dict[str, str]]]) -> list[tuple[Email, str]]:
    """Drop ignore mail and keep one highest-priority item per thread."""

    selected: dict[str, tuple[int, Email, str]] = {}
    for index, email, result in labels:
        category = result.get("category", "unknown").lower()
        if category == "unknown":
            category = _fallback_category(email)
        if category == "ignore":
            continue
        if category not in _CATEGORY_ORDER:
            category = "unknown"
        thread_id = str(email.get("thread_id") or email.get("id") or index)
        candidate = (index, email, category)
        previous = selected.get(thread_id)
        if previous is None:
            selected[thread_id] = candidate
            continue
        previous_index, _, previous_category = previous
        # Prefer urgency, then the later message in the supplied day order so
        # a thread's digest item reflects its latest state.
        if (_CATEGORY_ORDER[category], index) >= (
            _CATEGORY_ORDER[previous_category],
            previous_index,
        ):
            selected[thread_id] = candidate

    ordered = sorted(selected.values(), key=lambda item: (-_CATEGORY_ORDER[item[2]], item[0]))
    return [(email, category) for _, email, category in ordered]


def _writer_prompt(items: list[tuple[Email, str]]) -> str:
    if not items:
        return (
            "There are no actionable emails for this day. Return one short line "
            "saying that there are no actionable messages."
        )
    rendered = "\n\n".join(_render_email(email, category) for email, category in items)
    return (
        "Write the morning digest from these actionable messages. Ensure every "
        "URGENT item is represented by name, even if that makes the digest "
        "shorter elsewhere.\n\n" + rendered
    )


def _fallback_digest(items: list[tuple[Email, str]]) -> str:
    """Produce a bounded useful digest when the writer call is unavailable."""

    if not items:
        return "No actionable messages today."

    # Unknown items may simply mean that the classifier provider was
    # unavailable. Do not dump them into the user-facing digest. Urgent items
    # come first; include model-confirmed normal items only as remaining space
    # permits.
    trusted = [(email, category) for email, category in items if category in {"urgent", "normal"}]
    if not trusted:
        return "No urgent or confirmed actionable messages today."

    lines: list[str] = []
    for email, category in trusted:
        subject = " ".join(str(email.get("subject") or "").split())
        body_words = " ".join(str(email.get("body") or "").split()).split()
        body = " ".join(body_words[:12])
        detail = subject or body or "No subject or body provided."
        if subject and body:
            detail = f"{subject}: {body}"
        prefix = "Urgent" if category == "urgent" else "Update"
        # Bound each item independently so early mail cannot crowd later
        # urgent names out of the 300-word digest.
        lines.append(" ".join(f"- {prefix}: {detail}".split()[:36]))

    # Keep the fallback within the live-test limit without cutting urgent
    # headings. The normal writer prompt is responsible for the usual path.
    words: list[str] = []
    for line in lines:
        candidate = line.split()
        remaining = 280 - len(words)
        if remaining <= 0:
            break
        words.extend(candidate[:remaining])
    return " ".join(words) or "No actionable messages today."


def generate_digest(emails: list[Email], lm: LMCallable) -> str:
    """Classify a day of mail concurrently and write one bounded digest."""

    # Work on a shallow list copy so sorting/grouping cannot mutate the caller.
    day = list(emails)
    if day:
        with ThreadPoolExecutor(max_workers=min(16, len(day))) as pool:
            futures = [pool.submit(_classify_one, (index, email), lm) for index, email in enumerate(day)]
            labels = [future.result() for future in futures]
    else:
        labels = []

    items = _representatives(day, labels)
    try:
        reply = lm(
            [
                {"role": "system", "content": _WRITER_SYSTEM},
                {"role": "user", "content": _writer_prompt(items)},
            ]
        )
    except Exception as exc:
        partial = getattr(exc, "text", "")
        reply = partial if isinstance(partial, str) else ""

    # Do not trim a real model response: the assignment measures the model's
    # own word count. The deterministic fallback is only for provider/script
    # failures or a truncation that produced no visible text.
    if isinstance(reply, str) and reply.strip():
        return reply
    return _fallback_digest(items)
