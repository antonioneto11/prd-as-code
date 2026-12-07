#!/usr/bin/env python3
"""Assemble the self-contained `prd-as-code` skill.

The skill bundles copies of the templates, schemas, validators and three examples
so it works without cloning this repository. The copies are committed; this
script keeps them in sync and builds the downloadable zip.

    python tools/build_skill.py            # sync bundled files and write dist/prd-as-code.zip
    python tools/build_skill.py --check    # exit 1 if the bundled files are out of date
"""

from __future__ import annotations

import filecmp
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "prd-as-code"
EXAMPLES = ["password-reset", "shopping-cart", "autonomous-agent-purchase"]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def assemble(target: Path) -> None:
    """Write the generated parts of the skill into `target`."""
    shutil.copytree(ROOT / "templates", target / "assets" / "templates", ignore=IGNORE)
    for name in EXAMPLES:
        shutil.copytree(ROOT / "examples" / name, target / "assets" / "examples" / name, ignore=IGNORE)
    shutil.copytree(ROOT / "schemas", target / "scripts" / "schemas", ignore=IGNORE)
    shutil.copytree(ROOT / "validators", target / "scripts" / "validators", ignore=IGNORE)
    shutil.copy(ROOT / "LICENSE", target / "LICENSE")


def differences(a: Path, b: Path) -> list[str]:
    def walk(cmp: filecmp.dircmp, prefix: str = "") -> list[str]:
        out = [prefix + n for n in cmp.left_only + cmp.right_only + cmp.diff_files if n not in {"__pycache__", ".DS_Store"}]
        for name, sub in cmp.subdirs.items():
            if name != "__pycache__":
                out += walk(sub, f"{prefix}{name}/")
        return out
    return walk(filecmp.dircmp(a, b))


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp)
        assemble(fresh)
        if "--check" in sys.argv:
            stale = []
            for part in ("assets", "scripts"):
                if not (SKILL / part).exists():
                    stale.append(part + "/ (missing)")
                else:
                    stale += [f"{part}/{d}" for d in differences(fresh / part, SKILL / part)]
            if stale:
                print("Bundled skill files are out of date; run: python tools/build_skill.py\n  " + "\n  ".join(stale))
                return 1
            print("Skill bundle is up to date.")
            return 0
        for part in ("assets", "scripts"):
            shutil.rmtree(SKILL / part, ignore_errors=True)
            shutil.copytree(fresh / part, SKILL / part)
        shutil.copy(fresh / "LICENSE", SKILL / "LICENSE")

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    archive = dist / "prd-as-code.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(SKILL.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store":
                zf.write(path, Path("prd-as-code") / path.relative_to(SKILL))
    print(f"Synced {SKILL.relative_to(ROOT)} and wrote {archive.relative_to(ROOT)} ({archive.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
