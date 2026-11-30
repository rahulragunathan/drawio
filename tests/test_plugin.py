"""The repository is a one-plugin marketplace holding the create-diagram skill.

These pin what an installed copy needs: manifests Claude Code accepts, one
version source, and a skill that finds its own files wherever it is installed.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).parent.parent
SKILL_ROOT = REPO_ROOT / "skills" / "create-diagram"
MANIFESTS = REPO_ROOT / ".claude-plugin"


def frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert match, "SKILL.md has no frontmatter"
    return dict(
        line.split(":", 1)
        for line in match[1].splitlines()
        if re.match(r"^[a-z]+:", line)
    )


def test_plugin_manifest():
    # Fails if the release version drifts between plugin.json and the CHANGELOG,
    # if the marketplace lists anything but this plugin at the repo root, or if a
    # second version source exists that could hide a bump from auto-update.
    plugin = json.loads((MANIFESTS / "plugin.json").read_text())
    market = json.loads((MANIFESTS / "marketplace.json").read_text())
    changelog = (REPO_ROOT / "CHANGELOG.md").read_text()
    latest = re.search(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.M)[1]

    assert plugin["name"] == "drawio"
    assert plugin["version"] == latest
    assert market["name"] == "drawio" and market["owner"]["name"]
    assert [p["name"] for p in market["plugins"]] == ["drawio"]
    assert market["plugins"][0]["source"] == "./"
    assert "version" not in market["plugins"][0]
    assert "version" not in frontmatter((SKILL_ROOT / "SKILL.md").read_text())


def test_skill_layout():
    # Fails if the skill is not named create-diagram, or a bundled file SKILL.md
    # names is missing from the skill folder.
    text = (SKILL_ROOT / "SKILL.md").read_text()
    assert frontmatter(text)["name"].strip() == "create-diagram"
    named = set(re.findall(r"\$\{SKILL_DIR(?::\?[^}]*)?\}/([\w./-]+)", text))
    for expected in (
        "scripts/validate.py",
        "assets/build_template.py",
        "references/icons.md",
    ):
        assert expected in named, f"SKILL.md never names {expected}"
    missing = sorted(n for n in named if not (SKILL_ROOT / n).exists())
    assert not missing, missing
    assert (SKILL_ROOT / "assets" / "icon_names.txt.gz").is_file()


@pytest.mark.parametrize("manifest", ["plugin.json", "marketplace.json"])
def test_plugin_validates(manifest):
    # Fails if Claude Code rejects either manifest.
    claude = shutil.which("claude")
    if not claude:
        pytest.skip("claude is not installed")
    result = subprocess.run(
        [claude, "plugin", "validate", str(MANIFESTS / manifest)],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_skill_names_no_fixed_install_path():
    # Fails if a doc points at the old loose-skill install or packaging, or
    # SKILL.md names a bundled file relative to the caller's folder instead of
    # the skill's own.
    docs = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "AGENTS.md",
        *SKILL_ROOT.rglob("*.md"),
        *(REPO_ROOT / "docs").glob("*.md"),
    ]
    for path in docs:
        text = path.read_text()
        for stale in ("~/.claude/skills", "drawio.skill", "package_skill.py"):
            assert stale not in text, f"{path.relative_to(REPO_ROOT)} names {stale}"
    skill = (SKILL_ROOT / "SKILL.md").read_text()
    bare = re.findall(
        r"(?<![}/\w])(?:scripts|assets|references|examples)/[\w.-]+\.\w+", skill
    )
    assert not bare, f"SKILL.md names bundled files without ${{SKILL_DIR}}: {bare}"


def test_skill_names_files_the_way_every_tool_resolves():
    # Fails if SKILL.md uses ${CLAUDE_SKILL_DIR}, which only Claude Code fills in,
    # or runs a bundled script without the :? guard, so an unreplaced ${SKILL_DIR}
    # would run /scripts/...
    skill = (SKILL_ROOT / "SKILL.md").read_text()
    assert "CLAUDE_SKILL_DIR" not in skill
    assert "`${SKILL_DIR}` is the folder holding this SKILL.md" in skill
    # Outside table rows, which name files, a code span or bash block with a space in
    # it is a command (a program and its arguments), and its ${SKILL_DIR} must carry
    # the guard.
    body = "\n".join(line for line in skill.splitlines() if not line.startswith("|"))
    spans = re.findall(r"`([^`\n]+)`", body) + re.findall(
        r"(?ms)^[ \t]*```[^\n]*\n(.*?)^[ \t]*```", body
    )
    # Any spelling but the guarded one: ${SKILL_DIR}, $SKILL_DIR, "${SKILL_DIR}"/...
    unguarded_use = re.compile(r"\$SKILL_DIR\b|\$\{SKILL_DIR(?!:\?[^}]+\})")
    unguarded = [
        c for c in spans if re.search(r"\s", c.strip()) and unguarded_use.search(c)
    ]
    assert not unguarded, unguarded
