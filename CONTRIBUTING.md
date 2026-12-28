# Contributing

Thanks for helping make generated UI safer to ship.

## Development setup

No dependencies to install. Python 3.10 or newer is enough:

```bash
git clone https://github.com/faryal-anum/generative-ui-contract-tester.git
cd generative-ui-contract-tester
PYTHONPATH=src:tests python -m unittest discover -s tests
```

## Adding a rule

1. Add the rule to `RULES` in `src/generative_ui_contract_tester/rules.py`
   with a severity, category and one-line summary. Rule ids are stable API:
   never renumber or reuse one.
2. Implement the check in the matching `_check_*` method in
   `validator.py`. Findings need a JSON path, a plain-language message and
   a suggested fix.
3. Add tests for both the failing and the passing case.
4. Regenerate the catalogue tables in `README.md` and `docs/rules.md`
   (or edit them to match), and note the rule in `CHANGELOG.md`.

## Guidelines

- Keep the zero-dependency, offline, deterministic contract.
- Prefer conservative checks with clear fixes over clever heuristics that
  false-positive on legitimate specs.
- Example brand names must be invented; do not use real company data.
