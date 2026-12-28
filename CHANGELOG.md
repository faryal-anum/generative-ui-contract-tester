# Changelog

## 1.0.0 — 2026-12-28

Initial release.

- 52 contract rules across structure, accessibility, layout safety, action
  safety, design tokens, data binding, internationalization, content
  quality and security.
- WCAG contrast-ratio checking with large-text thresholds.
- Component, action and domain allowlists; design-token compliance for
  colors, spacing, radius, type scale and font families.
- 0–100 scoring with per-rule deduction caps, A–F grades, and a CI gate
  combining `--fail-on` severity with `--min-score`.
- Text, JSON, Markdown, HTML and SARIF reports.
- CLI (`validate` a file or directory, `rules` catalogue) and a Python API.
- Example specs, design tokens, config, demo script and generated reports.
- 181 tests, runnable with the standard library alone.
