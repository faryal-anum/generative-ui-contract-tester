"""Report renderers: text, JSON, Markdown, standalone HTML and SARIF."""
from __future__ import annotations

import html
import json

from .models import Report, Severity
from .rules import RULES

_SEVERITY_ICON = {Severity.ERROR: "✗", Severity.WARNING: "⚠", Severity.INFO: "ℹ"}


def to_text(report: Report) -> str:
    lines = [
        f"Generative UI contract report: {report.title or report.spec_id}",
        f"Score {report.score}/100 (grade {report.grade}) · "
        f"{report.errors} errors · {report.warnings} warnings · {report.infos} info · "
        f"{report.node_count} nodes · depth {report.max_depth}",
        "",
    ]
    if not report.findings:
        lines.append("✓ No findings. This spec is safe to render.")
    for finding in report.findings:
        lines.append(f"{_SEVERITY_ICON[finding.severity]} [{finding.rule_id}] "
                     f"{finding.path} — {finding.message}")
        if finding.suggestion:
            lines.append(f"    Fix: {finding.suggestion}")
    return "\n".join(lines) + "\n"


def to_json(report: Report) -> str:
    return json.dumps(report.to_dict(), indent=2) + "\n"


def to_markdown(report: Report) -> str:
    lines = [
        f"# Generative UI Contract Report — {report.title or report.spec_id}",
        "",
        f"**Score:** {report.score}/100 (grade {report.grade}) · "
        f"**Errors:** {report.errors} · **Warnings:** {report.warnings} · "
        f"**Info:** {report.infos} · **Nodes:** {report.node_count} · "
        f"**Max depth:** {report.max_depth}",
        "",
    ]
    if not report.findings:
        lines.append("No findings. This spec is safe to render.")
        return "\n".join(lines) + "\n"
    lines += ["| Severity | Rule | Path | Finding | Suggested fix |",
              "| --- | --- | --- | --- | --- |"]
    for f in report.findings:
        lines.append(f"| {f.severity.value} | {f.rule_id} | `{f.path}` | "
                     f"{f.message} | {f.suggestion} |")
    return "\n".join(lines) + "\n"


def to_html(report: Report) -> str:
    rows = "\n".join(
        f'<tr class="sev-{f.severity.value}"><td>{f.severity.value}</td>'
        f"<td><code>{f.rule_id}</code></td><td><code>{html.escape(f.path)}</code></td>"
        f"<td>{html.escape(f.message)}</td><td>{html.escape(f.suggestion)}</td></tr>"
        for f in report.findings
    ) or '<tr><td colspan="5">No findings. This spec is safe to render.</td></tr>'
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Generative UI Contract Report — {html.escape(report.title or report.spec_id)}</title>
<style>
body{{font-family:Inter,system-ui,sans-serif;background:#0b1020;color:#e8ecf8;margin:0;padding:32px}}
.card{{max-width:1080px;margin:auto;background:#121a33;border:1px solid #26325c;border-radius:20px;padding:28px}}
.score{{font-size:56px;font-weight:800;color:#7ee2b8}}
table{{width:100%;border-collapse:collapse;margin-top:20px;font-size:14px}}
th,td{{text-align:left;padding:10px;border-bottom:1px solid #26325c;vertical-align:top}}
.sev-error td:first-child{{color:#ff8a8a;font-weight:700}}
.sev-warning td:first-child{{color:#ffd479;font-weight:700}}
.sev-info td:first-child{{color:#8ec5ff;font-weight:700}}
code{{color:#a9b8ff}}
</style></head><body><div class="card">
<h1>Generative UI Contract Report</h1>
<p>{html.escape(report.title or report.spec_id)}</p>
<div class="score">{report.score}/100 <small>grade {report.grade}</small></div>
<p>{report.errors} errors · {report.warnings} warnings · {report.infos} info ·
{report.node_count} nodes · max depth {report.max_depth}</p>
<table><thead><tr><th>Severity</th><th>Rule</th><th>Path</th><th>Finding</th><th>Fix</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>
"""


def to_sarif(report: Report) -> str:
    used = sorted({f.rule_id for f in report.findings})
    level = {Severity.ERROR: "error", Severity.WARNING: "warning", Severity.INFO: "note"}
    document = {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [{
            "tool": {"driver": {
                "name": "generative-ui-contract-tester",
                "informationUri": "https://github.com/faryal-anum/generative-ui-contract-tester",
                "rules": [{"id": rule_id,
                           "shortDescription": {"text": RULES[rule_id][2]},
                           "defaultConfiguration": {"level": level[RULES[rule_id][0]]}}
                          for rule_id in used],
            }},
            "results": [{
                "ruleId": f.rule_id,
                "level": level[f.severity],
                "message": {"text": f.message},
                "locations": [{"physicalLocation": {
                    "artifactLocation": {"uri": report.source or report.spec_id},
                    "region": {"snippet": {"text": f.path}},
                }}],
            } for f in report.findings],
        }],
    }
    return json.dumps(document, indent=2) + "\n"


RENDERERS = {"text": to_text, "json": to_json, "markdown": to_markdown,
             "html": to_html, "sarif": to_sarif}


def render(report: Report, fmt: str) -> str:
    if fmt not in RENDERERS:
        raise ValueError(f"unknown format {fmt!r}; choose from {sorted(RENDERERS)}")
    return RENDERERS[fmt](report)
