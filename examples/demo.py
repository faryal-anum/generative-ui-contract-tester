"""Run the validator on both example specs through the Python API.

Usage:  python examples/demo.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from generative_ui_contract_tester import Config, validate_spec  # noqa: E402
from generative_ui_contract_tester.report import to_text  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> int:
    config = Config.from_file(HERE / "config.json")
    config.load_tokens_file(HERE / "design-tokens.json")
    for name in ("good-finance-dashboard.json", "bad-generated-screen.json"):
        spec = json.loads((HERE / name).read_text(encoding="utf-8"))
        report = validate_spec(spec, config, source=name)
        print(to_text(report))
        print(f"Gate (fail on error): {'PASS' if report.gate_passes('error') else 'FAIL'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
