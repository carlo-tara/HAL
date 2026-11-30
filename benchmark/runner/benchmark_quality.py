"""Analisi prompt e quality-check delle risposte benchmark (T2-09, rv7 N28).

Spostamento meccanico di codice da `app/benchmark_models.py` (nessun
riscrittura).
"""

from __future__ import annotations

import contextlib
import os
import re
import subprocess
import sys
from html.parser import HTMLParser

from .benchmark_parsing import (
    _NO_JSON,
    extract_html_document,
    json_document,
    parse_json_document,
)
from .benchmark_settings import CHARS_PER_A4_PAGE

# Gate 3: modalità ammesse per ciascuna famiglia task.
# Alcune combinazioni sono semanticamente incompatibili (es. traduzione + chunking).
TASK_FAMILY_ALLOWED_MODES: dict[str, list[str]] = {
    "translation": ["single_pass", "source_chunks"],
    "source": ["single_pass", "source_chunks"],
    "reasoning": ["single_pass", "plan_then_solve"],
    "math": ["single_pass", "plan_then_solve"],
    "coding": ["single_pass", "plan_then_solve"],
    "general": ["single_pass", "plan_then_solve", "source_chunks"],
}


def _mode_allowed_for_family(family: str, mode: str) -> bool:
    """Verifica se una modalit\u00e0 di esecuzione \u00e8 ammessa per una famiglia task."""
    allowed = TASK_FAMILY_ALLOWED_MODES.get(family)
    if allowed is None:
        return True  # famiglie sconosciute non bloccano
    return mode in allowed


def analyze_prompt(prompt: dict, *, source_chars: int = 0) -> dict:
    """Apply a cheap task contract before deciding whether Laya can add value."""
    text = prompt["prompt"].lower()
    arguments = prompt.get("arguments", {})
    has_source = "source" in prompt
    is_translation = bool(arguments.get("lingua_destinazione")) or any(
        term in text for term in ("traduci", "tradurre", "translation", "translate")
    )
    if is_translation:
        family = "translation"
    elif has_source or any(
        term in text for term in ("estrai", "estrazione", "riassumi", "summarize", "extract")
    ):
        family = "source"
    elif any(
        term in text for term in ("html", "javascript", "python", "codice", "programma", "funzione")
    ):
        family = "coding"
    elif any(
        term in text
        for term in (
            "calcola",
            "calcolare",
            "calculation",
            "calculate",
            "percentuale",
            "ricavo",
            "utile",
        )
    ):
        family = "math"
    elif any(
        term in text
        for term in (
            "logica",
            "logico",
            "deduci",
            "deduzione",
            "vincoli",
            "puzzle",
            "scatole",
        )
    ):
        family = "reasoning"
    else:
        family = "general"

    explicit_plan = any(
        term in text
        for term in (
            "piano di implementazione",
            "scomponi la richiesta",
            "passaggi ordinati prima",
        )
    )
    if family == "source" and has_source and source_chars > CHARS_PER_A4_PAGE:
        mode = "source_chunks"
    else:
        mode = "plan_then_solve" if explicit_plan else "single_pass"
    # Tiny, atomic general prompts gain little from a remote preflight call.
    laya_recommended = family != "general" or len(text) >= 400 or explicit_plan
    return {
        "task_family": family,
        "execution_mode": mode,
        "source_chars": source_chars,
        "has_source": has_source,
        "explicit_plan": explicit_plan,
        "laya_recommended": laya_recommended,
        "task_contract": {
            "family": family,
            "required_strategy": {
                "reasoning": "reasoning_check",
                "math": "math_check",
                "coding": "requirements_check",
                "source": "grounded_extract",
                "translation": "faithful_translate",
                "general": "direct_answer",
            }[family],
            "execution_mode": mode,
            "preserve_source_order": has_source,
            "respect_output_format": any(
                term in text for term in ("json", "html", "solo il codice", "formato")
            ),
        },
    }


def quality_check_passes(check: dict, text: str) -> bool:
    kind = check["type"]
    folded = text.casefold()
    if kind == "contains_any":
        return any(value.casefold() in folded for value in check["values"])
    if kind == "absent":
        return not any(value.casefold() in folded for value in check["values"])
    if kind == "json":
        return json_document(text)
    if kind == "html":
        return extract_html_document(text) is not None
    return len(text.strip()) >= check["value"]


def evaluate_quality(prompt: dict, text: str) -> dict | None:
    checks = prompt.get("quality")
    if not checks:
        return None
    results = [
        {
            "label": check.get("label", check["type"]),
            "passed": quality_check_passes(check, text),
        }
        for check in checks
    ]
    passed = sum(result["passed"] for result in results)
    return {
        "passed": passed,
        "total": len(results),
        "score": round(passed / len(results), 2),
        "checks": results,
    }


# ── T2-12 (rv8 N30): correttezza a gold answer ───────────────────────────────────
#
# I controlli `quality` restano euristiche di formato; il blocco `gold` dichiara
# per ogni prompt un esito verificabile in modo deterministico (risultato atteso
# per logica/matematica, match su schema per JSON, codice eseguito come test).

_JS_HARNESS = r"""
const fs = require('fs');
const code = fs.readFileSync(process.argv[1], 'utf8');
const listeners = new Set();
function makeEl(tag) {
  const el = {
    tag, children: [], attrs: {}, textContent: '', innerHTML: '', className: '',
    style: {}, dataset: {},
    setAttribute(k, v) { this.attrs[k] = v; },
    getAttribute(k) { return this.attrs[k] || null; },
    appendChild(c) { this.children.push(c); return c; },
    removeChild(c) { return c; },
    addEventListener(t) { listeners.add(t); },
    removeEventListener() {},
    querySelector() { return makeEl('div'); },
    querySelectorAll() { return []; },
    focus() {}, blur() {}, click() {},
    getBoundingClientRect() { return { width: 0, height: 0 }; },
    closest() { return null; }, contains() { return false; },
  };
  return el;
}
const doc = {
  readyState: 'complete', body: makeEl('body'), documentElement: makeEl('html'),
  head: makeEl('head'),
  createElement: (t) => makeEl(t),
  createTextNode: (t) => ({ nodeType: 3, textContent: t }),
  getElementById: () => makeEl('div'),
  querySelector: () => makeEl('div'),
  querySelectorAll: () => [],
  addEventListener: (t) => listeners.add(t),
  removeEventListener: () => {},
};
const store = (name) => new Proxy({}, {
  get(t, k) {
    if (k === 'length') return 0;
    throw new Error('storage non ammesso: ' + name + '.' + String(k));
  },
  set() { throw new Error('storage non ammesso: ' + name); },
});
const win = {
  document: doc,
  addEventListener: (t) => listeners.add(t),
  removeEventListener: () => {},
  requestAnimationFrame: (cb) => setTimeout(() => cb(Date.now()), 0),
  cancelAnimationFrame: () => {},
  localStorage: store('localStorage'),
  sessionStorage: store('sessionStorage'),
};
try {
  const fn = new Function('document', 'window', 'localStorage', 'sessionStorage',
    'navigator', 'alert', 'confirm', 'prompt', code);
  fn(doc, win, win.localStorage, win.sessionStorage, { userAgent: 'node' },
    () => {}, () => true, '');
} catch (e) {
  console.log('EVAL_FAIL', String((e && e.message) || e).slice(0, 160));
  process.exit(0);
}
const keyboard = ['keydown', 'keyup', 'keypress', 'input'];
const hasKeyboard = [...listeners].some((t) => keyboard.includes(t));
const hasClick = [...listeners].some((t) => ['click', 'pointerdown', 'mousedown'].includes(t));
console.log(hasKeyboard ? 'KEYBOARD_OK' : 'KEYBOARD_MISSING', hasClick ? 'CLICK_OK' : 'CLICK_MISSING');
"""

_ITALIAN_MARKERS = (
    "perché",
    "poiché",
    "anche",
    "questo",
    "questa",
    "quello",
    "sono ",
    "delle ",
    "degli ",
    "nella ",
    "dello ",
    "della ",
    "invece",
)
_SPANISH_MARKERS = (
    "porque",
    "también",
    "pero",
    "cuando",
    "donde",
    "muy ",
    "está",
    "estos",
    "estas",
    "sobre ",
    "entre ",
)


def _gold_claims(check: dict, text: str) -> bool:
    folded = text.casefold()
    for group in check["all_of"]:
        if not any(variant.casefold() in folded for variant in group):
            return False
    for group in check.get("none_of") or []:
        if any(variant.casefold() in folded for variant in group):
            return False
    return True


def _numeric_forms(value: float) -> set[str]:
    """Forme testuali ammesse per un valore atteso (separatori IT/EN/thousand)."""
    number = round(abs(float(value)), 6)
    int_part = str(int(number))
    fracs: set[str] = set()
    repr_str = repr(number)
    if "." in repr_str:
        frac = repr_str.split(".", 1)[1].rstrip("0")
        if frac:
            fracs.add(frac)
    two_decimals = f"{number:.2f}".split(".", 1)[1].rstrip("0")
    if two_decimals:
        fracs.add(two_decimals)
    spaced: list[str] = []
    groups = int_part
    while len(groups) > 3:
        spaced.insert(0, groups[-3:])
        groups = groups[:-3]
    spaced.insert(0, groups)
    bases = {int_part}
    for sep in (".", ",", "'", " "):
        bases.add(sep.join(spaced))
    forms: set[str] = set()
    for base in bases:
        forms.add(base)
        for frac in fracs:
            forms.add(f"{base}.{frac}")
            forms.add(f"{base},{frac}")
    return forms


def _gold_numeric(check: dict, text: str) -> bool:
    for value in check["values"]:
        if not any(form in text for form in _numeric_forms(float(value))):
            return False
    return True


def _gold_json_schema(check: dict, text: str) -> bool:
    doc = parse_json_document(text)
    if doc is _NO_JSON:
        return False
    arrays: list[list] = []
    if isinstance(doc, list):
        arrays.append(doc)
    elif isinstance(doc, dict):
        arrays.extend(value for value in doc.values() if isinstance(value, list))
    else:
        return False
    min_items = check.get("min_items", 1)
    groups = check.get("item_any_key_groups") or []
    for arr in arrays:
        if len(arr) < min_items or not all(isinstance(item, dict) for item in arr):
            continue
        if not all(
            any(variant in {key.casefold() for key in item} for variant in group)
            for item in arr
            for group in groups
        ):
            continue
        folded = text.casefold()
        if all(mention.casefold() in folded for mention in check.get("mentions") or []):
            return True
    return False


class _HtmlScan(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.inline_tags: set[str] = set()
        self.external_ref = False
        self.chunks: list[str] = []
        self._script = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {name.lower(): (value or "") for name, value in attrs}
        if tag in {"style", "script"} and not attr_map.get("src"):
            self.inline_tags.add(tag)
        if tag == "script" and attr_map.get("src"):
            self.external_ref = True
        if tag == "link" and attr_map.get("href", "").startswith(("http://", "https://", "//")):
            self.external_ref = True
        if tag in {"img", "iframe"} and attr_map.get("src", "").startswith(
            ("http://", "https://", "//")
        ):
            self.external_ref = True
        self._script = tag == "script"

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._script = False

    def handle_data(self, data: str) -> None:
        if self._script:
            self.chunks.append(data)


def _gold_html_contract(check: dict, text: str) -> bool:
    document = extract_html_document(text)
    if document is None:
        return False
    scan = _HtmlScan()
    scan.feed(document)
    scan.close()
    if scan.external_ref:
        return False
    folded = document.casefold()
    storage = [check.get("forbid_storage") or ["localstorage", "sessionstorage", "document.cookie"]]
    if any(token in folded for group in storage for token in group):
        return False
    script_text = "\n".join(scan.chunks).casefold()
    script_ok = any(
        variant in script_text
        for group in check.get("required_script_any") or [[]]
        for variant in group
    )
    restart_ok = any(
        variant in folded for group in check.get("restart_any") or [[]] for variant in group
    )
    return script_ok and restart_ok


def _gold_translation_contract(check: dict, text: str) -> bool:
    if len(text.strip()) < check.get("min_chars", 1):
        return False
    folded = text.casefold()
    it_hits = sum(folded.count(marker) for marker in _ITALIAN_MARKERS)
    es_hits = sum(folded.count(marker) for marker in _SPANISH_MARKERS)
    max_ratio = check.get("max_italian_ratio", 0.0)
    total = it_hits + es_hits
    return total > 0 and it_hits / total <= max_ratio


def _gold_js_contract(check: dict, text: str) -> bool:
    import shutil
    import tempfile

    node = shutil.which(check.get("runtime", "node"))
    if node is None:
        return False
    document = extract_html_document(text)
    if document is None:
        return False
    scripts = re.findall(
        r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>",
        document,
        re.DOTALL | re.IGNORECASE,
    )
    joined = "\n;\n".join(scripts)
    if not joined.strip():
        return False
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as handle:
        handle.write(joined)
        script_path = handle.name
    try:
        proc = subprocess.run(  # noqa: S603 — il benchmark esegue codice generato dal modello: subprocess isolato (-I), senza shell, con timeout
            [node, "-e", _JS_HARNESS, script_path],
            capture_output=True,
            text=True,
            timeout=check.get("timeout_s", 15),
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    finally:
        with contextlib.suppress(OSError):
            os.unlink(script_path)
    out = proc.stdout or ""
    return "EVAL_FAIL" not in out and "KEYBOARD_OK" in out and "CLICK_OK" in out


def _gold_py_exec(check: dict, text: str) -> bool:
    blocks = re.findall(r"```(?:python|py)\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if not blocks:
        return False
    combined = "\n".join(blocks)
    test_code = check.get("test_code", "")
    if not test_code.strip():
        return False
    try:
        proc = subprocess.run(  # noqa: S603 — il benchmark esegue codice generato dal modello: subprocess isolato (-I), senza shell, con timeout
            [sys.executable, "-I", "-c", combined + "\n" + test_code],
            capture_output=True,
            text=True,
            timeout=check.get("timeout_s", 10),
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    if proc.returncode != 0:
        return False
    expected = check.get("expected_output", "")
    return expected in proc.stdout


_GOLD_CHECKERS = {
    "claims": _gold_claims,
    "numeric": _gold_numeric,
    "json_schema": _gold_json_schema,
    "html_contract": _gold_html_contract,
    "translation_contract": _gold_translation_contract,
    "js_contract": _gold_js_contract,
    "py_exec": _gold_py_exec,
}


def gold_check_passes(check: dict, text: str) -> bool:
    checker = _GOLD_CHECKERS.get(check["type"])
    if checker is None:
        raise ValueError(f"tipo gold sconosciuto: {check['type']}")
    return checker(check, text)


def evaluate_correctness(prompt: dict, text: str) -> dict | None:
    """Score di correttezza a gold answer: esiti deterministici, non euristiche."""
    gold = prompt.get("gold")
    if not gold:
        return None
    results = [
        {
            "label": check.get("label", check["type"]),
            "passed": gold_check_passes(check, text),
        }
        for check in gold
    ]
    passed = sum(result["passed"] for result in results)
    return {
        "passed": passed,
        "total": len(results),
        "score": round(passed / len(results), 2),
        "checks": results,
    }
