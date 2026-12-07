"""Shared command-line runner for the validators."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Callable

from rules import enforce
from spec import Finding, Spec, discover, load

Check = Callable[[Spec], list[Finding]]


def run(paths: list[str], checks: list[Check], allow_placeholders: bool = False) -> dict[str, list[Finding]]:
    results: dict[str, list[Finding]] = {}
    products = discover(paths)
    for root in products:
        spec = load(root)
        findings = list(spec.findings)
        for check in checks:
            findings += check(spec)
        if allow_placeholders:
            findings = [f for f in findings if f.rule != "VAL-013"]
        results[str(root)] = enforce(spec, findings)
    return results


def main(checks: list[Check], description: str, argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("paths", nargs="*", default=["."],
                        help="Product directories (containing product.yaml) or folders to search for them.")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures.")
    parser.add_argument("--allow-placeholders", action="store_true",
                        help="Skip VAL-013. Only for checking unfilled templates.")
    args = parser.parse_args(argv)

    results = run(args.paths, checks, args.allow_placeholders)
    if not results:
        print("No product.yaml found under: " + ", ".join(args.paths), file=sys.stderr)
        sys.exit(2)

    failed = False
    for findings in results.values():
        errors = [f for f in findings if f.severity == "error"]
        warnings = [f for f in findings if f.severity == "warning"]
        failed |= bool(errors) or (args.strict and bool(warnings))

    if args.format == "json":
        payload = [
            {"product": root, "passed": not any(f.severity == "error" for f in findings),
             "findings": [f.as_dict() for f in findings]}
            for root, findings in results.items()
        ]
        print(json.dumps(payload, indent=2))
    else:
        for root, findings in results.items():
            errors = sum(f.severity == "error" for f in findings)
            warnings = len(findings) - errors
            mark = "FAIL" if errors or (args.strict and warnings) else "PASS"
            print(f"{mark}  {root}  ({errors} errors, {warnings} warnings)")
            for finding in findings:
                print(f"      {finding}")
    sys.exit(1 if failed else 0)
