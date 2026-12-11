#!/usr/bin/env python3
"""pdf_ops.py — operazioni strutturali su PDF (lato output) per a-knowledge.

Distillato da anthropics/skills `pdf` (Apache 2.0, pin:
a-agentzero/references/anthropic-skills-source.md), adattato al canone HAL:
CPU-first, zero token, dipendenze già presenti nel gateway (pypdf, reportlab).

Subcomandi:
  info        pagine, cifratura, campi modulo, metadati
  merge       unisce PDF in ordine
  split       un file per pagina (o per range) in una directory
  extract     sottoselezione di pagine (es. "1-3,5,8-") in un nuovo file
  stamp       filigrana di testo su ogni pagina (overlay, opaca, angolata)
  meta        legge o scrive i metadati del documento
  encrypt     protezione con password (AES-256; opz. solo-stampa)
  forms       elenca i campi modulo; con --data JSON li compila in un nuovo file

Uso: python3 pdf_ops.py <subcomando> ... --help per i dettagli.
Exit: 0 OK, 1 errore, 2 uso errato. Output su stdout in formato chiave: valore.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _open(path: Path, **kw):
    from pypdf import PdfReader

    reader = PdfReader(str(path), **kw)
    if reader.is_encrypted and not kw.get("password"):
        raise SystemExit(f"ERRORE: {path} è cifrato; passare --password")
    return reader


def _writer_from(reader):
    from pypdf import PdfWriter

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    return writer


def _parse_ranges(spec: str, total: int) -> list[int]:
    """'1-3,5,8-' → indici 0-based, nell'ordine dato."""
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, _, b = part.partition("-")
            start = int(a) if a else 1
            end = int(b) if b else total
            out.extend(range(start - 1, min(end, total)))
        else:
            out.append(int(part) - 1)
    bad = [i for i in out if i < 0 or i >= total]
    if bad:
        raise SystemExit(f"ERRORE: pagine fuori range {total}: {[i + 1 for i in bad]}")
    return out


def cmd_info(args: argparse.Namespace) -> int:
    reader = _open(args.pdf, password=args.password or None)
    meta = reader.metadata
    fields = list((reader.get_fields() or {}).keys())
    print(f"file: {args.pdf}")
    print(f"pagine: {len(reader.pages)}")
    print(f"cifrato: {'sì' if reader.is_encrypted else 'no'}")
    if meta:
        for k in ("/Title", "/Author", "/Subject", "/Producer"):
            if meta.get(k):
                print(f"meta{k[1:].lower()}: {meta[k]}")
    if fields:
        print(f"campi_modulo: {len(fields)}")
        print("campi: " + ", ".join(fields[:50]))
    return 0


def cmd_merge(args: argparse.Namespace) -> int:
    from pypdf import PdfWriter

    writer = PdfWriter()
    for src in args.pdf:
        reader = _open(Path(src), password=args.password or None)
        for page in reader.pages:
            writer.add_page(page)
    out = Path(args.out)
    with out.open("wb") as fh:
        writer.write(fh)
    print(f"out: {out}")
    print(f"pagine: {len(writer.pages)}")
    return 0


def cmd_split(args: argparse.Namespace) -> int:
    from pypdf import PdfWriter

    reader = _open(args.pdf, password=args.password or None)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    stem = args.pdf.stem
    n = 0
    for i, page in enumerate(reader.pages, 1):
        writer = PdfWriter()
        writer.add_page(page)
        with (outdir / f"{stem}_p{i:04d}.pdf").open("wb") as fh:
            writer.write(fh)
        n += 1
    print(f"out_dir: {outdir}")
    print(f"file: {n}")
    return 0


def cmd_extract(args: argparse.Namespace) -> int:
    from pypdf import PdfWriter

    reader = _open(args.pdf, password=args.password or None)
    idx = _parse_ranges(args.pages, len(reader.pages))
    writer = PdfWriter()
    for i in idx:
        writer.add_page(reader.pages[i])
    with Path(args.out).open("wb") as fh:
        writer.write(fh)
    print(f"out: {args.out}")
    print(f"pagine: {len(idx)}")
    return 0


def cmd_stamp(args: argparse.Namespace) -> int:
    from io import BytesIO

    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas

    reader = PdfReader(str(args.pdf))
    writer = PdfWriter()
    for page in reader.pages:
        w = float(page.mediabox.width)
        h = float(page.mediabox.height)
        buf = BytesIO()
        c = canvas.Canvas(buf, pagesize=(w, h))
        c.saveState()
        c.setFillColorRGB(*args.rgb, alpha=args.opacity)
        c.setFont(args.font, args.size)
        c.translate(w / 2, h / 2)
        c.rotate(args.angle)
        c.drawCentredString(0, 0, args.text)
        c.restoreState()
        c.save()
        buf.seek(0)
        overlay = PdfReader(buf).pages[0]
        page.merge_page(overlay)
        writer.add_page(page)
    with Path(args.out).open("wb") as fh:
        writer.write(fh)
    print(f"out: {args.out}")
    print(f"pagine: {len(writer.pages)}")
    return 0


def cmd_meta(args: argparse.Namespace) -> int:
    reader = _open(args.pdf, password=args.password or None)
    writer = _writer_from(reader)
    writes = {
        "title": args.title,
        "author": args.author,
        "subject": args.subject,
        "creator": args.creator,
    }
    if any(v is not None for v in writes.values()):
        for field, value in writes.items():
            if value is not None:
                writer.add_metadata({"/" + field.capitalize(): value})
        with Path(args.out).open("wb") as fh:
            writer.write(fh)
        print(f"out: {args.out}")
    meta = writer.metadata
    if meta:
        for k, v in meta.items():
            if isinstance(v, str):
                print(f"meta{k}: {v}")
    return 0


def cmd_encrypt(args: argparse.Namespace) -> int:
    from pypdf.constants import UserAccessPermissions as UAP

    reader = _open(args.pdf, password=args.password or None)
    writer = _writer_from(reader)
    kw: dict = {"algorithm": "AES-256"}
    if args.owner:
        kw["owner_password"] = args.owner
    if args.restrict:
        # permissions_flag = bitmask dei permessi CONSENTITI (pypdf).
        kw["permissions_flag"] = UAP.PRINT if args.print_only else UAP.NONE
    writer.encrypt(args.user, **kw)
    with Path(args.out).open("wb") as fh:
        writer.write(fh)
    print(f"out: {args.out}")
    print("cifrato: AES-256")
    return 0


def cmd_forms(args: argparse.Namespace) -> int:
    reader = _open(args.pdf, password=args.password or None)
    fields = reader.get_fields() or {}
    if not args.data:
        print(f"campi: {len(fields)}")
        for name, fld in fields.items():
            print(f"  {name}\t{fld.get('/FT', '?')}\t{str(fld.get('/V', ''))[:40]}")
        return 0
    writer = _writer_from(reader)
    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    unknown = [k for k in data if k not in fields]
    if unknown:
        raise SystemExit(f"ERRORE: campi non presenti nel modulo: {unknown[:10]}")
    writer.update_page_form_field_values(writer.pages[0], data)
    with Path(args.out).open("wb") as fh:
        writer.write(fh)
    print(f"out: {args.out}")
    print(f"campi_compilati: {len(data)}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pdf_ops.py", description=(__doc__ or "").strip().splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("info", help="panoramica del documento")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_info)

    sp = sub.add_parser("merge", help="unisce PDF in ordine")
    sp.add_argument("pdf", nargs="+", type=Path)
    sp.add_argument("--out", required=True)
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_merge)

    sp = sub.add_parser("split", help="un file per pagina")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("outdir", type=Path)
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_split)

    sp = sub.add_parser("extract", help="sottoselezione pagine (es. 1-3,5)")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("--pages", required=True)
    sp.add_argument("--out", required=True)
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_extract)

    sp = sub.add_parser("stamp", help="filigrana di testo su ogni pagina")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("--out", required=True)
    sp.add_argument("--text", required=True)
    sp.add_argument("--opacity", type=float, default=0.15)
    sp.add_argument("--angle", type=float, default=45)
    sp.add_argument("--size", type=float, default=60)
    sp.add_argument("--font", default="Helvetica-Bold")
    sp.add_argument("--rgb", type=float, nargs=3, default=(0.5, 0.5, 0.5))
    sp.set_defaults(fn=cmd_stamp)

    sp = sub.add_parser("meta", help="legge/scrive metadati")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("--out")
    sp.add_argument("--title")
    sp.add_argument("--author")
    sp.add_argument("--subject")
    sp.add_argument("--creator")
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_meta)

    sp = sub.add_parser("encrypt", help="protegge con password AES-256")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("--out", required=True)
    sp.add_argument("--user", required=True, help="password di apertura")
    sp.add_argument("--owner", help="password proprietario (per cambi permessi)")
    sp.add_argument("--print-only", action="store_true", help="consente solo la stampa")
    sp.add_argument("--restrict", action="store_true")
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_encrypt)

    sp = sub.add_parser("forms", help="elenca o compila campi modulo")
    sp.add_argument("pdf", type=Path)
    sp.add_argument("--data", type=Path, help="JSON {nome_campo: valore}")
    sp.add_argument("--out")
    sp.add_argument("--password", default="")
    sp.set_defaults(fn=cmd_forms)
    return p


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    if (
        args.cmd == "meta"
        and (args.title or args.author or args.subject or args.creator)
        and not args.out
    ):
        print("ERRORE: con metadati in scrittura serve --out", file=sys.stderr)
        return 2
    if args.cmd == "forms" and args.data and not args.out:
        print("ERRORE: con --data serve --out", file=sys.stderr)
        return 2
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
