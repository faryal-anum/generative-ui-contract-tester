"""Command line interface.

Exit codes: 0 = gate passed, 1 = gate failed, 2 = usage or IO error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import Config
from .report import RENDERERS, render
from .rules import RULES
from .validator import validate_spec


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="generative-ui-contract-tester",
        description="Validate agent-generated UI specs before they render.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate one spec file or a directory of specs")
    validate.add_argument("path", help="Spec JSON file, or a directory scanned for *.json specs")
    validate.add_argument("--format", choices=sorted(RENDERERS), default="text")
    validate.add_argument("--fail-on", choices=["error", "warning", "info", "never"],
                          default="error", help="Lowest severity that fails the gate")
    validate.add_argument("--min-score", type=int, default=0,
                          help="Minimum 0-100 score required to pass")
    validate.add_argument("--config", help="JSON config: allowlists, tokens, thresholds")
    validate.add_argument("--tokens", help="Design tokens JSON file")
    validate.add_argument("--output", "-o", help="Write the report to this file instead of stdout")

    sub.add_parser("rules", help="Print the rule catalogue")
    return parser


def _spec_files(path: Path) -> list[Path]:
    if path.is_dir():
        return sorted(p for p in path.rglob("*.json")
                      if "output" not in p.parts)
    return [path]


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "rules":
        for rule_id in sorted(RULES):
            severity, category, summary = RULES[rule_id]
            print(f"{rule_id:12} {severity.value:8} {category:16} {summary}")
        return 0

    path = Path(args.path)
    if not path.exists():
        print(f"error: path not found: {path}", file=sys.stderr)
        return 2
    try:
        config = Config.from_file(args.config) if args.config else Config()
        if args.tokens:
            config.load_tokens_file(args.tokens)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: could not load config: {exc}", file=sys.stderr)
        return 2

    files = _spec_files(path)
    if not files:
        print(f"error: no spec files found under {path}", file=sys.stderr)
        return 2

    rendered: list[str] = []
    gate_ok = True
    for file in files:
        try:
            spec = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"error: could not read spec {file}: {exc}", file=sys.stderr)
            return 2
        # A tokens/config file inside a scanned directory is not a spec.
        if path.is_dir() and isinstance(spec, dict) and "root" not in spec:
            continue
        report = validate_spec(spec, config, source=str(file))
        if not report.gate_passes(args.fail_on, args.min_score):
            gate_ok = False
        rendered.append(render(report, args.format))

    output = "\n".join(rendered)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(output, end="" if output.endswith("\n") else "\n")
    return 0 if gate_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
