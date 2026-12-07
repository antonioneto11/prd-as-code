"""The downloadable skill: valid metadata, bundle in sync, and usable on its own."""

import json
import re
import subprocess
import sys

from conftest import ROOT

SKILL = ROOT / "skills" / "prd-as-code"


def _frontmatter():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    block = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
    return dict(line.split(": ", 1) for line in block.splitlines())


def test_frontmatter_is_valid_for_upload():
    meta = _frontmatter()
    assert set(meta) <= {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    assert meta["name"] == SKILL.name and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["name"])
    assert 0 < len(meta["description"]) <= 200  # stays within the strictest known upload limit


def test_bundled_files_are_in_sync():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "build_skill.py"), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout


def test_skill_references_exist():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for rel in set(re.findall(r"`((?:references|assets|scripts)/[^`<\s]+)`", text)):
        assert (SKILL / rel).exists(), f"SKILL.md points at missing {rel}"


def test_bundled_validator_runs_standalone():
    result = subprocess.run([sys.executable, "scripts/validators/validate.py", "assets", "--strict", "--allow-placeholders"],
                            cwd=SKILL, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.count("PASS") == 6


def test_plugin_manifests():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    assert plugin["name"] == "prd-as-code"
    assert market["plugins"][0]["name"] == plugin["name"] and market["plugins"][0]["source"] == "./"
