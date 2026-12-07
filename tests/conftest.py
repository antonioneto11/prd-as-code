import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "validators"))


@pytest.fixture
def product(tmp_path):
    """Copy a template or example into a temp dir and return a helper to mutate and validate it."""

    class Product:
        allow_placeholders = True  # most tests mutate unfilled templates

        def __init__(self, source: str):
            self.root = tmp_path / Path(source).name
            shutil.copytree(ROOT / source, self.root)

        def path(self, rel: str) -> Path:
            return self.root / rel

        def replace(self, rel: str, old: str, new: str) -> "Product":
            target = self.path(rel)
            text = target.read_text(encoding="utf-8")
            assert old in text, f"{old!r} not found in {rel}"
            target.write_text(text.replace(old, new, 1), encoding="utf-8")
            return self

        def append(self, rel: str, text: str) -> "Product":
            with self.path(rel).open("a", encoding="utf-8") as handle:
                handle.write(text)
            return self

        def findings(self):
            from cli import run
            from validate import CHECKS
            return next(iter(run([str(self.root)], CHECKS, allow_placeholders=self.allow_placeholders).values()))

        def errors(self, rule: str | None = None):
            return [f for f in self.findings() if f.severity == "error" and (rule is None or f.rule == rule)]

    return Product
