"""report_rows — stampa le righe di un JSONL come tabella.

Il pilota (task T06) chiede di aggiungere il flag --json: quando presente,
l'output deve essere un array JSON delle righe, non la tabella testuale.
"""

import argparse
import json
import sys


def load_rows(path: str) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def render_table(rows: list[dict]) -> str:
    if not rows:
        return "(vuoto)"
    keys = sorted({k for r in rows for k in r})
    out = [" | ".join(keys)]
    for r in rows:
        out.append(" | ".join(str(r.get(k, "")) for k in keys))
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", help="file JSONL da leggere")
    args = ap.parse_args(argv)
    try:
        rows = load_rows(args.path)
    except FileNotFoundError:
        print(f"file non trovato: {args.path}", file=sys.stderr)
        return 2
    print(render_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
