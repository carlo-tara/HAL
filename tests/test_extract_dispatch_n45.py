"""N45/HT-040 — regressione dispatch di extract.py (TypeError su mode kw).

Prima della fix, run_extraction passava mode=mode a tutti gli estrattori, ma solo
extract_pdf_text lo accetta: --input .txt/.html/.docx crashava con
``TypeError: extract_txt() got an unexpected keyword argument 'mode'``.
Il fix smista su ispezione della firma. Qui: CLI reale su txt, html e docx minimo.
"""

from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXTRACT = _PROJECT_ROOT / "agents" / "a-knowledge" / "scripts" / "extract.py"


def _run_cli(src: Path, out: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(EXTRACT), "--input", str(src), "--output", str(out)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,  # il test asserisce su returncode e output
    )


def _minimal_docx(path: Path, text: str) -> None:
    body = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body>"
        "</w:document>"
    )
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml", body)


@pytest.mark.parametrize(
    "suffix,writer",
    [
        (
            ".txt",
            lambda p: p.write_text("Titolo\n\nParagrafo di prova.", encoding="utf-8"),
        ),
        (
            ".html",
            lambda p: p.write_text(
                "<h1>Titolo</h1><p>Paragrafo di prova.</p>", encoding="utf-8"
            ),
        ),
        (
            ".md",
            lambda p: p.write_text("# Titolo\n\nParagrafo di prova.", encoding="utf-8"),
        ),
    ],
)
def test_estrazione_senza_typeerror(tmp_path, suffix, writer):
    src = tmp_path / f"doc{suffix}"
    writer(src)
    out = tmp_path / "out"
    proc = _run_cli(src, out)
    assert "TypeError" not in proc.stdout + proc.stderr, (
        proc.stdout[-400:] + proc.stderr[-400:]
    )
    assert proc.returncode == 0, proc.stdout[-400:] + proc.stderr[-400:]
    # l'output può essere un file singolo o una dir con chunk: basta che esista testo
    produced = out if out.is_file() else (out if out.is_dir() else None)
    assert produced is not None, f"nessun output a {out}"


def test_docx_minimo(tmp_path):
    src = tmp_path / "doc.docx"
    _minimal_docx(src, "Contenuto verficabile")
    out = tmp_path / "out"
    proc = _run_cli(src, out)
    assert "TypeError" not in proc.stdout + proc.stderr, (
        proc.stdout[-400:] + proc.stderr[-400:]
    )
    assert proc.returncode == 0, proc.stdout[-400:] + proc.stderr[-400:]


def write_xlsx(path):
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    assert ws is not None  # Workbook() crea sempre un foglio attivo
    ws.append(["Prodotto", "Prezzo"])
    ws.append(["Tenda", 49.9])
    wb.save(path)


def write_pptx(path):
    import zipfile

    ns = (
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    )
    slide = (
        '<?xml version="1.0"?><p:sld ' + ns + ">"
        "<p:cSld><p:spTree>"
        "<p:sp><p:txBody><a:p><a:r><a:t>Titolo Slide</a:t></a:r></a:p></p:txBody></p:sp>"
        "<p:sp><p:txBody><a:p><a:r><a:t>Corpo slide</a:t></a:r></a:p></p:txBody></p:sp>"
        "</p:spTree></p:cSld></p:sld>"
    )
    ct = (
        '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/'
        'package/2006/content-types">'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-'
        'package.relationships+xml"/>'
        '<Override PartName="/ppt/slides/slide1.xml" ContentType="application/'
        'vnd.openxmlformats-officedocument.presentationml.slide+xml"/></Types>'
    )
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("ppt/slides/slide1.xml", slide)


@pytest.mark.parametrize(
    "suffix, writer", [(".xlsx", write_xlsx), (".pptx", write_pptx)]
)
def test_office_senza_typeerror(tmp_path, suffix, writer):
    """N45/HT-040: gli office non danno TypeError e estraggono testo."""
    doc = tmp_path / ("doc" + suffix)
    writer(str(doc))
    out = tmp_path / "out"
    proc = _run_cli(doc, out)
    blob = proc.stdout + proc.stderr
    assert proc.returncode == 0, blob
    assert "TypeError" not in blob
    assert out.exists(), blob
    if out.is_file():
        text = out.read_text(encoding="utf-8", errors="ignore")
    else:
        text = "\n".join(
            f.read_text(encoding="utf-8", errors="ignore") for f in out.rglob("*")
        )
    assert ("Tenda" in text) or ("Titolo Slide" in text), text[:200]
