"""verify_services — oracolo T04.

Confronta un file JSONL/JSON di servizi {id, port} con docs/mcp-endpoints.json
(campo port_local). Exit 0 se identici, 1 altrimenti.
"""

import json
import sys


def main(argv):
    if len(argv) != 3:
        print("uso: verify_services.py <out.json> <registry.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            got_list = json.load(fh)
        with open(argv[2], encoding="utf-8") as fh:
            reg = json.load(fh)
    except Exception as exc:  # noqa: BLE001 — l'oracolo deve solo dire rosso
        print(f"lettura fallita: {exc}", file=sys.stderr)
        return 1
    if not isinstance(got_list, list):
        return 1
    want = {x["id"]: str(x.get("port_local", "")) for x in reg.get("services", [])}
    got = {x.get("id"): str(x.get("port", "")) for x in got_list}
    ok = got == want
    if not ok:
        diff = {
            k: (got.get(k), want.get(k))
            for k in set(got) | set(want)
            if got.get(k) != want.get(k)
        }
        print(f"diff (got, want): {diff}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
