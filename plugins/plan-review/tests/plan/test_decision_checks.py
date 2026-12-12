from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from plan_review.plan.decision_checks import (
    SettledDecision,
    decision_problems,
    parse_decisions_md,
)
from plan_review.plan.model import Plan

ISSUE = {"id": "7", "kind": "issue", "title": "Add hints"}
SESSION = {"id": "class:Session", "name": "Session", "kind": "class", "status": "added"}


def minimal(**extra: Any) -> dict[str, Any]:
    return {"issue": ISSUE, "summary": "Hint button.", **extra}


def test_plan_decision_requires_nonempty_valid_targets() -> None:
    plan = Plan.model_validate(
        minimal(
            classes=[SESSION],
            decisions=[
                {
                    "id": "decision:1",
                    "topic": "Storage",
                    "decision": "Session store",
                    "choice": "Keep in memory",
                    "targets": ["class:Session"],
                }
            ],
        )
    )
    assert "decision:1" in plan.element_ids()

    with pytest.raises(ValidationError, match="targets"):
        Plan.model_validate(
            minimal(
                classes=[SESSION],
                decisions=[
                    {
                        "id": "decision:1",
                        "topic": "Storage",
                        "decision": "Session store",
                        "choice": "Keep in memory",
                        "targets": [],
                    }
                ],
            )
        )

    with pytest.raises(ValidationError, match="class:Missing"):
        Plan.model_validate(
            minimal(
                classes=[SESSION],
                decisions=[
                    {
                        "id": "decision:1",
                        "topic": "Storage",
                        "decision": "Session store",
                        "choice": "Keep in memory",
                        "targets": ["class:Missing"],
                    }
                ],
            )
        )


def test_parse_decisions_md_skips_out_of_scope() -> None:
    md = """# Decisions for #91: Title

## Settled-decisions check
- **Where the check lives**: Both plan-time validate and review-time check.
- Plain title: still extracted

## Out of scope
- Migration of old plans
- **Future work**: deferred

## Viewer
- **Decisions tab**: Add a tab
"""
    assert parse_decisions_md(md) == [
        SettledDecision(topic="Settled-decisions check", decision="Where the check lives"),
        SettledDecision(topic="Settled-decisions check", decision="Plain title"),
        SettledDecision(topic="Viewer", decision="Decisions tab"),
    ]


def test_decision_problems_reports_missing_decision(tmp_path: Path) -> None:
    decisions_path = tmp_path / "decisions.md"
    decisions_path.write_text(
        "# Decisions for #91: Title\n\n"
        "## Storage\n"
        "- **Session store**: Keep in memory\n"
        "- **Retention**: Drop on restart\n\n"
        "## Out of scope\n"
        "- Cloud sync\n",
        encoding="utf-8",
    )
    incomplete = Plan.model_validate(
        minimal(
            classes=[SESSION],
            decisions=[
                {
                    "id": "decision:1",
                    "topic": "Storage",
                    "decision": "session store",
                    "choice": "Keep in memory",
                    "targets": ["class:Session"],
                }
            ],
        )
    )
    problems = decision_problems(incomplete, decisions_path)
    assert len(problems) == 1
    assert "Retention" in problems[0]

    complete = Plan.model_validate(
        minimal(
            classes=[SESSION],
            decisions=[
                {
                    "id": "decision:1",
                    "topic": "Storage",
                    "decision": "session store",
                    "choice": "Keep in memory",
                    "targets": ["class:Session"],
                },
                {
                    "id": "decision:2",
                    "topic": "Storage",
                    "decision": "Retention",
                    "choice": "Drop on restart",
                    "targets": ["class:Session"],
                },
            ],
        )
    )
    assert decision_problems(complete, decisions_path) == []
    assert decision_problems(incomplete, tmp_path / "missing.md") == []
