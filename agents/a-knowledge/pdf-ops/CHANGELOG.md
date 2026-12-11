# Changelog — pdf-ops

## [1.0.0] - 2026-12-10

### Added

- Prima versione: operazioni strutturali PDF lato output (merge/split/extract/stamp/meta/encrypt/forms) via `scripts/pdf_ops.py` (pypdf + reportlab, già nel gateway). Distillato da `anthropics/skills/pdf`; non adottati OCR (via `doc_extract --needs_ocr`), pdfplumber e pdftk. Pin: `a-agentzero/references/anthropic-skills-source.md`.
