"""The Antigravity CLI (agy) adapter: its generated files, install and upgrade."""

import json
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath

import pytest
from conftest import PLUGIN

from plan_review.cli import main
from plan_review.harness import generate, upgrade
from plan_review.harness.adapters import agy
from plan_review.harness.distribution import releases, wheel
from plan_review.harness.workflow import load_workflow

FILES = PLUGIN / "src" / "plan_review" / "harness" / "adapters" / "agy_files"
ROLES = ["grill-explorer", "architect", "implementer", "test-reviewer", "code-reviewer"]


def generated() -> dict[PurePosixPath, str]:
    return agy.HARNESS.files(load_workflow(PLUGIN / "workflow"))


def skill() -> str:
    return (FILES / "skills" / "plan-review-ship" / "SKILL.md").read_text(encoding="utf-8")


def agent(role: str) -> str:
    return (FILES / "agents" / f"plan-review-{role}.md").read_text(encoding="utf-8")


def frontmatter(text: str) -> str:
    assert text.startswith("---\n")
    return text.split("---\n", 2)[1]


def test_agy_files_go_inside_the_package() -> None:
    root = PurePosixPath("src/plan_review/harness/adapters/agy_files")

    assert sorted(generated()) == sorted(
        [
            root / "skills/plan-review-ship/SKILL.md",
            *(root / f"agents/plan-review-{role}.md" for role in ROLES),
        ]
    )
    for path in generated():
        assert (PLUGIN / path).is_file()


def test_agy_skill_frontmatter_and_marker() -> None:
    text = skill()
    ship = load_workflow(PLUGIN / "workflow").ship

    assert text.startswith("---\n")
    header = frontmatter(text)
    assert "name: plan-review-ship\n" in header
    assert f"description: {json.dumps(ship.description)}\n" in header
    assert "disable-model-invocation: true\n" in header
    assert "model:" not in header
    assert text.split("---\n", 2)[2].startswith(f"\n<!-- {agy.MARK}")


def test_agy_skill_uses_agy_headless_invocation_and_polling_wait() -> None:
    text = skill()

    assert "agy -p" in text
    assert "--agent" in text
    assert "--model" in text
    assert "--effort" in text
    assert "--output-format text" in text
    assert "--dangerously-skip-permissions" in text
    assert "background `run_command`" in text
    assert "plan-review wait ID --timeout 240" in text
    assert "serve ID --detach" in text
    assert ".agents/agents/<name>.md" in text
    assert "~/.gemini/config/agents/<name>.md" in text
    assert "plan-review-architect" in text
    assert "{{ " not in text and "{{" not in text


@pytest.mark.parametrize("role", ROLES)
def test_agy_agents_have_valid_frontmatter_and_inherit_model(role: str) -> None:
    workflow = load_workflow(PLUGIN / "workflow").agents[role]
    text = agent(role)
    header = frontmatter(text)

    assert f"name: plan-review-{role}\n" in header
    assert f"description: {json.dumps(workflow.description)}\n" in header
    assert "mainAgent: true\n" in header
    assert "subagent: true\n" in header
    assert "model: inherit\n" in header
    assert "effort" not in header
    assert "AGENTS.md" in text.split("---\n", 2)[2]
    assert "{{" not in text


def tools_of(role: str) -> list[str]:
    header = frontmatter(agent(role)).split("tools:\n", 1)[1]
    return re.findall(r"^  - ([a-z_]+)$", header, re.MULTILINE)


@pytest.mark.parametrize(
    ("role", "expected_tools"),
    [
        ("grill-explorer", ["read_file", "write_file", "run_command"]),
        ("architect", ["read_file", "write_file", "run_command"]),
        ("implementer", ["read_file", "edit_file", "write_file", "run_command"]),
        ("test-reviewer", ["read_file", "run_command"]),
        ("code-reviewer", ["read_file", "run_command"]),
    ],
)
def test_agy_agent_tools_are_least_privilege(role: str, expected_tools: list[str]) -> None:
    assert tools_of(role) == expected_tools


def test_agy_files_name_nothing_from_other_harnesses() -> None:
    forbidden = re.compile(
        r"claude|codex|opencode|Monitor|run_in_background|Skill tool|"
        r"plan-review:[a-z]|\$ship|\.toml",
        re.IGNORECASE,
    )

    for path, text in generated().items():
        assert forbidden.findall(text) == [], path
    for role in ROLES:
        assert "AGENTS.md" in agent(role)
    assert "edit anything under `.agents/`" in agent("implementer")


def test_a_changed_agy_file_is_reported_stale(tmp_path: Path) -> None:
    shutil.copytree(PLUGIN / "workflow", tmp_path / "workflow")
    generate.write_files(tmp_path)
    target = tmp_path / "src/plan_review/harness/adapters/agy_files/agents/plan-review-architect.md"
    target.write_bytes(target.read_bytes() + b"<!-- edited -->\n")

    assert generate.stale_files(tmp_path) == [
        "src/plan_review/harness/adapters/agy_files/agents/plan-review-architect.md"
    ]


# --- config & launch ------------------------------------------------------------------


def test_agy_config_accepts_gemini_models_and_efforts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".plan-review").mkdir()
    (tmp_path / ".plan-review" / "config.json").write_text(
        json.dumps(
            {
                "harness": {
                    "agy": {
                        "architect": {"model": "gemini-4-neon", "effort": "xhigh"},
                        "implementer": {"model": "gemini-4-hydrogen", "effort": "low"},
                        "code-reviewer": {"model": "gemini-4-carbon", "effort": "max"},
                    }
                }
            }
        )
    )

    assert main(["config", "--harness", "agy"]) == 0
    settings = json.loads(capsys.readouterr().out)["settings"]["harness"]["agy"]
    assert settings["architect"] == {"model": "gemini-4-neon", "effort": "xhigh"}
    assert settings["implementer"] == {"model": "gemini-4-hydrogen", "effort": "low"}
    assert settings["code-reviewer"] == {"model": "gemini-4-carbon", "effort": "max"}


def test_agy_launch_returns_configured_model_and_effort(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".plan-review").mkdir()
    (tmp_path / ".plan-review" / "config.json").write_text(
        json.dumps(
            {
                "harness": {
                    "agy": {
                        "architect": {"model": "gemini-4-neon", "effort": "xhigh"},
                        "implementer": {"model": "gemini-4-hydrogen", "effort": "medium"},
                    }
                }
            }
        )
    )

    assert main(["launch", "architect", "--harness", "agy"]) == 0
    launched = json.loads(capsys.readouterr().out)
    assert launched["agent"] == "plan-review-architect"
    assert launched["model"] == "gemini-4-neon"
    assert launched["effort"] == "xhigh"

    assert main(["launch", "implementer", "--harness", "agy"]) == 0
    launched_impl = json.loads(capsys.readouterr().out)
    assert launched_impl["agent"] == "plan-review-implementer"
    assert launched_impl["model"] == "gemini-4-hydrogen"
    assert launched_impl["effort"] == "medium"


def test_agy_launch_defaults_to_none_and_accepts_effort_without_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".plan-review").mkdir()
    (tmp_path / ".plan-review" / "config.json").write_text(
        json.dumps({"harness": {"agy": {"code-reviewer": {"effort": "high"}}}})
    )

    assert main(["launch", "architect", "--harness", "agy"]) == 0
    defaulted = json.loads(capsys.readouterr().out)
    assert defaulted["model"] is None
    assert defaulted["effort"] is None

    assert main(["launch", "code-reviewer", "--harness", "agy"]) == 0
    effort_only = json.loads(capsys.readouterr().out)
    assert effort_only["model"] is None
    assert effort_only["effort"] == "high"


def test_agy_replace_uses_project_agent_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".agents" / "agents").mkdir(parents=True)
    (tmp_path / ".agents" / "agents" / "code-reviewer.md").write_text(
        "---\nname: code-reviewer\n---\n"
    )
    (tmp_path / ".plan-review").mkdir()
    (tmp_path / ".plan-review" / "config.json").write_text(
        json.dumps({"harness": {"agy": {"replace": ["code-reviewer"]}}})
    )

    assert main(["launch", "code-reviewer", "--harness", "agy"]) == 0
    assert json.loads(capsys.readouterr().out)["agent"] == "code-reviewer"


def test_agy_config_rejects_unknown_effort(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / ".plan-review").mkdir()
    (tmp_path / ".plan-review" / "config.json").write_text(
        json.dumps(
            {"harness": {"agy": {"architect": {"model": "gemini-4-neon", "effort": "turbo"}}}}
        )
    )

    assert main(["config", "--harness", "agy"]) == 1
    assert "effort" in capsys.readouterr().err


# --- install --------------------------------------------------------------------------


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))
    monkeypatch.delenv("CODEX_HOME", raising=False)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    return folder


def test_install_writes_the_skill_and_agents_to_gemini_config(home: Path) -> None:
    assert main(["install", "agy"]) == 0

    config = home / ".gemini" / "config"
    assert (config / "skills" / "plan-review-ship" / "SKILL.md").read_text("utf-8") == skill()
    assert sorted(p.name for p in (config / "agents").iterdir()) == sorted(
        f"plan-review-{role}.md" for role in ROLES
    )


def test_install_refuses_a_file_it_did_not_write_and_replaces_its_own(
    home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    mine = home / ".gemini" / "config" / "skills" / "plan-review-ship" / "SKILL.md"
    mine.parent.mkdir(parents=True)
    mine.write_text("my own skill\n")

    assert main(["install", "agy"]) == 1

    assert mine.as_posix() in capsys.readouterr().err
    assert mine.read_text() == "my own skill\n"
    assert not (home / ".gemini" / "config" / "agents").exists()

    mine.write_text(f"<!-- {agy.MARK} -->\nolder\n")

    assert main(["install", "agy"]) == 0
    assert mine.read_text("utf-8") == skill()


def test_install_agy_leaves_other_harnesses_folders_alone(home: Path) -> None:
    assert main(["install", "agy"]) == 0

    assert not (home / ".agents").exists()
    assert not (home / ".codex").exists()
    assert not (home / ".config" / "opencode").exists()


# --- upgrade --------------------------------------------------------------------------

WHEEL = "https://example.com/plan-review--v1.0.0/plan_review-1.0.0-py3-none-any.whl"


class Runs:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []

    def __call__(self, argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        self.calls.append(argv)
        return subprocess.CompletedProcess(argv, 0, stdout="")


@pytest.fixture
def online(home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Runs:
    tool = tmp_path / "tools" / "plan-review"
    (tool / "lib").mkdir(parents=True)
    (tool / "uv-receipt.toml").write_text("[tool]\n")
    runs = Runs()
    release = {
        "tag_name": "plan-review--v1.0.0",
        "assets": [{"name": "plan_review-1.0.0-py3-none-any.whl", "browser_download_url": WHEEL}],
    }
    monkeypatch.setattr(upgrade, "PACKAGE_ROOT", tool / "lib")
    monkeypatch.setattr(releases, "fetch_releases", lambda: [release])
    monkeypatch.setattr(wheel.shutil, "which", lambda name: f"/bin/{name}")
    monkeypatch.setattr(wheel.subprocess, "run", runs)
    return runs


def test_upgrade_with_only_agy_installs_agy_only(online: Runs) -> None:
    main(["install", "agy"])

    assert main(["upgrade"]) == 0

    assert online.calls == [
        ["/bin/uv", "tool", "install", "--force", WHEEL],
        ["/bin/uv", "tool", "dir", "--bin"],
        ["/bin/plan-review", "install", "agy"],
    ]


def test_upgrade_with_agy_and_codex_refreshes_both(online: Runs) -> None:
    main(["install", "agy"])
    main(["install", "codex"])

    assert main(["upgrade"]) == 0

    assert online.calls[2][1:] == ["install", "agy"]
    assert online.calls[-1][1:] == ["install", "codex"]
    assert len(online.calls) == 6
