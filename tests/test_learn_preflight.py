"""HT-025 — /learn > preflight: il registro apprendimenti come filtro pre-sessione.

Canone: `agents/a-agentzero/learn/SKILL.md` §Preflight. Il registro ha schema
`SL-MMDD-NN` con campi `stato:`/`sev:` (interiorizzato da InnerCircle 2026-11-30,
promosso ex owner-decision 2026-12-09). Il generatore è deterministico e puro:
- `stato:aperta`  → § Loop aperti (→ voce nel ToDo del consumer)
- `stato:canone` con tag harness/sync:safe → § Recidive tool/ambiente
- `stato:canone` altri tag → § Canone per track (data più recente prima)
- `fatto`/`volatile`/`superato` → mai in checklist; contatori in § Archivi.
Path del registro configurabile per consumer: --registry > env
HAL_SESSION_LEARNINGS > product/session-learnings.md (cwd). Nessuna scrittura.
"""

from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

_project_root = str(Path(__file__).resolve().parents[1])
_SCRIPT = (
    Path(_project_root) / "agents" / "a-agentzero" / "scripts" / "learn_preflight.py"
)


def _load_lp():
    spec = importlib.util.spec_from_file_location("learn_preflight", _SCRIPT)
    assert spec is not None and spec.loader is not None
    lp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lp)
    return lp


REGISTRY = """# Session Learnings — Changelog

## Schema del registro (dal 2026-11-30)

Testo del canone del registro.

## 2026-11-28

### Progetto

- **SL-1128-01 · Estrazione stile PDF** (`docs/x.md`) — stato:canone · sev:n.a. — `scripts/extract.py` fa la cosa. run fit9 `[E]`. [pdf-style]
- **SL-1128-02 · Giallo varianti** — stato:superato · sev:n.a. — chiusa da SL-1128-01 → § Superati. [pdf-style]
- **SL-1128-03 · Saldo crediti** — stato:volatile · sev:monetario — saldo post run 12 cr. [gamma-aparto]

### HAL

- **SL-1128-04 · timeout_ms stringa** — stato:canone · sev:visibile — il tool terminal rifiuta `timeout_ms` serializzato; omettere il parametro. Riferimento: [tool-pitfalls §parametri](docs/tp.md). [harness]

## 2026-11-30

### Progetto

- **SL-1130-01 · init 4 ambigua** — stato:aperta · sev:decisionale — €15k/mese ricorrente o una tantum: portare in sessione. → ToDo #cowabunga. [cowabunga]
- **SL-1130-02 · Decisione board** — stato:fatto · sev:n.a. — cowabunga abortito. [cowabunga]
- **SL-1130-03 · Verifica aritmetica** — stato:canone · sev:silenzioso — autoverifica post-scrittura su ogni deliverable analitico. [registro] [icp-c8]
- **SL-1130-04 · Sync symlink agents** — stato:canone · sev:n.a. — mount L0/L1 ripassati. [sync:safe]

## § Fatti volatili

- **V-01 · Saldo Gamma** — 12 cr al 2026-11-28.

## § Superati

- **S-01 · Giallo varianti** — sostituito da #FDCE00 (SL-1128-01).
"""


class TestParse(unittest.TestCase):
    def setUp(self) -> None:
        self.lp = _load_lp()
        self.entries = self.lp.parse_entries(REGISTRY)

    def test_tutte_le_voci_sono_parsate(self) -> None:
        self.assertEqual(len(self.entries), 8)
        self.assertEqual(
            {e["id"] for e in self.entries},
            {
                "SL-1128-01",
                "SL-1128-02",
                "SL-1128-03",
                "SL-1128-04",
                "SL-1130-01",
                "SL-1130-02",
                "SL-1130-03",
                "SL-1130-04",
            },
        )

    def test_campi_di_schema(self) -> None:
        by_id = {e["id"]: e for e in self.entries}
        self.assertEqual(by_id["SL-1130-01"]["stato"], "aperta")
        self.assertEqual(by_id["SL-1130-01"]["sev"], "decisionale")
        self.assertEqual(by_id["SL-1130-01"]["tags"], ["cowabunga"])
        self.assertIn("init 4", by_id["SL-1130-01"]["title"].lower())

    def test_tag_minuscoli_solo_escludono_inline_e_link(self) -> None:
        # `[E]` inline mai tag; il link markdown [testo](url) mai tag.
        self.assertEqual(self.entries[0]["tags"], ["pdf-style"])
        e4 = next(e for e in self.entries if e["id"] == "SL-1128-04")
        self.assertEqual(e4["tags"], ["harness"])
        # tag multipli: il primo è il track
        e3 = next(e for e in self.entries if e["id"] == "SL-1130-03")
        self.assertEqual(e3["tags"], ["registro", "icp-c8"])

    def test_corpo_prima_frase(self) -> None:
        e = next(x for x in self.entries if x["id"] == "SL-1130-01")
        self.assertIn("€15k", e["summary"])


class TestBuild(unittest.TestCase):
    def setUp(self) -> None:
        self.lp = _load_lp()
        self.out = self.lp.build_preflight(self.lp.parse_entries(REGISTRY), "reg.md")

    def test_aperta_in_loop(self) -> None:
        loop = self.out.split("## Loop aperti")[1].split("##")[0]
        self.assertIn("SL-1130-01", loop)
        self.assertIn("[ ]", loop)

    def test_harness_e_sync_in_recidive(self) -> None:
        rec = self.out.split("## Recidive")[1].split("##")[0]
        self.assertIn("SL-1128-04", rec)
        self.assertIn("SL-1130-04", rec)
        self.assertNotIn("SL-1130-01", rec)

    def test_canone_per_track_esclude_harness(self) -> None:
        track = self.out.split("## Canone per track")[1].split("## Archivi")[0]
        self.assertIn("### pdf-style", track)
        self.assertIn("SL-1128-01", track)
        # cowabunga ha solo aperta/fatto: nessun gruppo di canone
        self.assertNotIn("### cowabunga", track)
        self.assertNotIn("SL-1128-04", track)

    def test_fatto_superato_volatile_mai_in_checklist(self) -> None:
        checklist_part = self.out.split("## Archivi")[0]
        for eid in ("SL-1128-02", "SL-1128-03", "SL-1130-02"):
            self.assertNotIn(eid, checklist_part)

    def test_archivi_contatori(self) -> None:
        arch = self.out.split("## Archivi")[1]
        self.assertIn("1 Superati", arch)
        self.assertIn("1 Fatti volatili", arch)

    def test_max_capa_le_righe_checklist(self) -> None:
        out = self.lp.build_preflight(
            self.lp.parse_entries(REGISTRY), "reg.md", max_items=2
        )
        self.assertEqual(out.count("- [ ]"), 2)


class TestCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.lp = _load_lp()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.reg = Path(self.tmp.name) / "session-learnings.md"
        self.reg.write_text(REGISTRY, encoding="utf-8")
        self.old_env = {}
        for key in ("HAL_SESSION_LEARNINGS",):
            self.old_env[key] = os.environ.pop(key, None)
        self.addCleanup(
            lambda: [
                os.environ.__setitem__(k, v)
                if v is not None
                else os.environ.pop(k, None)
                for k, v in self.old_env.items()
            ]
        )

    def _main(self, argv):
        buf = StringIO()
        old_cwd = os.getcwd()
        os.chdir(self.tmp.name)
        try:
            with redirect_stdout(buf):
                rc = self.lp.main(argv)
            return rc, buf.getvalue()
        finally:
            os.chdir(old_cwd)

    def test_registry_mancante_esce_2(self) -> None:
        rc, _ = self._main(["--registry", os.path.join(self.tmp.name, "no-such.md")])
        self.assertEqual(rc, 2)

    def test_registry_flag_ok(self) -> None:
        rc, out = self._main(["--registry", str(self.reg)])
        self.assertEqual(rc, 0)
        self.assertIn("## Loop aperti", out)
        self.assertIn("SL-1130-01", out)

    def test_env_override(self) -> None:
        os.environ["HAL_SESSION_LEARNINGS"] = str(self.reg)
        rc, out = self._main([])
        self.assertEqual(rc, 0)
        self.assertIn("## Loop aperti", out)

    def test_default_cwd_product(self) -> None:
        (Path(self.tmp.name) / "product").mkdir()
        (Path(self.tmp.name) / "product" / "session-learnings.md").write_text(
            REGISTRY, encoding="utf-8"
        )
        rc, out = self._main([])
        self.assertEqual(rc, 0)
        self.assertIn("SL-1128-01", out)


if __name__ == "__main__":
    unittest.main()
