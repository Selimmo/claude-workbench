"""Check that every settled decision in decisions.md is represented in plan.json."""

import re
from dataclasses import dataclass
from pathlib import Path

from plan_review.plan.model import Plan

_HEADING = re.compile(r"^##\s+(.+?)\s*$")
_BOLD_ITEM = re.compile(r"^[-*]\s+\*\*(.+?)\*\*\s*(?::.*)?$")
_PLAIN_ITEM = re.compile(r"^[-*]\s+([^:]+?)\s*(?::.*)?$")


@dataclass(frozen=True)
class SettledDecision:
    """One settled decision parsed from `decisions.md`."""

    topic: str
    decision: str


def parse_decisions_md(text: str) -> list[SettledDecision]:
    """Extract `## <topic>` and bullet decision titles, skipping `## Out of scope`."""
    topic = ""
    items: list[SettledDecision] = []
    for raw in text.splitlines():
        line = raw.strip()
        if heading := _HEADING.match(line):
            topic = heading.group(1)
            continue
        if not topic or topic.casefold() == "out of scope":
            continue
        if bold := _BOLD_ITEM.match(line):
            items.append(SettledDecision(topic=topic, decision=bold.group(1).strip()))
        elif plain := _PLAIN_ITEM.match(line):
            items.append(SettledDecision(topic=topic, decision=plain.group(1).strip()))
    return items


def decision_problems(plan: Plan, decisions_path: Path) -> list[str]:
    """Return one error per settled decision in `decisions_path` missing from `plan.decisions`."""
    if not decisions_path.exists():
        return []
    settled = parse_decisions_md(decisions_path.read_text(encoding="utf-8"))
    covered = {d.decision.strip().casefold() for d in plan.decisions}
    return [
        f"decisions: settled decision '{item.decision}' ({item.topic}) is not in plan.decisions"
        for item in settled
        if item.decision.strip().casefold() not in covered
    ]
