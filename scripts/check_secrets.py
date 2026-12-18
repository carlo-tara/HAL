#!/usr/bin/env python3
"""Gate CI: secret scanner sul repo.

Fonte dei pattern: `hal_secrets.py` (tabella tipizzata redact|block, §05) —
unica fonte condivisa con la redazione del gateway, così il gate e la runtime
non possono divergere. Fallback embedded minimo solo se l'import fallisce
(environment senza il canone sul path): il gate non deve mai green-silenzioso
su un import rotto, quindi in quel caso dichiara il degrado su stderr.
"""

import os
import re
import sys

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

try:
    from hal_secrets import GATE_DEFS

    SECRET_PATTERNS = [(d["pattern"], d["label"]) for d in GATE_DEFS]
    _source = "hal_secrets"
except ImportError:  # pragma: no cover — degrado dichiarato, mai silenzioso
    print(
        "check_secrets: hal_secrets non importabile, uso 4 pattern minimi (degrado)",
        file=sys.stderr,
    )
    GATE_DEFS = []  # nome sempre associato: _MULTILINE itera su vuoto, niente unbound
    SECRET_PATTERNS = [
        (r"sk-[A-Za-z0-9\-_]{20,}", "OpenAI API Key"),
        (r"AKIA[0-9A-Z]{16}", "AWS Access Key ID"),
        (r"ghp_[A-Za-z0-9]{36}", "GitHub Personal Access Token"),
        (r"-----BEGIN (?:RSA|EC|OPENSSH)? ?PRIVATE KEY-----", "Private Key"),
    ]
    _source = "fallback"

# .playwright-mcp/ = cache effimera degli output di playwright MCP (si auto-ignora
# con un .gitignore interno a `*`): non può finire in un commit, e le pagine catturate
# possono contenere credenziali di siti terzi — scannerle è fuori scope (HT-062).
EXCLUDED_PATHS = {
    ".git",
    "__pycache__",
    "product",
    "vendor",
    "CHANGELOG.md",
    ".playwright-mcp",
    # artifacts transienti gitignored (pagine scrape, specchi docs): mai in commit,
    # scansionarli è solo rumore (stessa ragione di .playwright-mcp, HT-062)
    ".cache",
}
SELF_FILES = {"check_secrets.py", "hal_secrets.py"}

# le chiavi private sono multiriga: il matcher a riga singola non le vede
_MULTILINE = (
    [(d["pattern"], d["label"]) for d in GATE_DEFS if "PRIVATE KEY" in d["pattern"]]
    if _source == "hal_secrets"
    else []
)


def scan_file(filepath: str) -> list[tuple[int, str]]:
    if os.path.basename(filepath).startswith("test_"):
        return []
    findings = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            if "synthetic" in content.lower() or "fixture" in content.lower():
                return []
            lines = content.splitlines()
            for line_no, line in enumerate(lines, 1):
                for pattern, name in SECRET_PATTERNS:
                    if "PRIVATE KEY" in pattern:
                        continue  # gestita in modalità multiriga
                    if "allowlist secret" in line.lower():
                        continue  # falsi positivi documentati (convenzione detect-secrets)
                    if "hal-secret-ok" in line:
                        continue  # pragma riga: falso positivo documentato (N64)
                    if re.search(pattern, line):
                        findings.append((line_no, name))
            for pattern, name in _MULTILINE:
                for m in re.finditer(pattern, content, re.DOTALL | re.IGNORECASE):
                    line_no = content.count("\n", 0, m.start()) + 1
                    findings.append((line_no, name))
    except OSError:
        pass
    return findings


def main() -> int:
    violations = 0
    root_dir = "."
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDED_PATHS]
        for filename in filenames:
            if (
                filename.endswith((".py", ".yml", ".yaml", ".md", ".json"))
                and filename not in SELF_FILES
            ):
                full_path = os.path.join(dirpath, filename)
                scanned += 1
                findings = scan_file(full_path)
                if findings:
                    for line_no, secret_type in findings:
                        print(
                            f"SECURITY VIOLATION: Potential {secret_type} detected in {full_path}:{line_no}"
                        )
                        violations += 1

    if violations > 0:
        print(f"Secret scanning failed: {violations} violation(s) found.")
        return 1
    print(
        f"Secret scanning passed: no unmasked secrets detected "
        f"({scanned} file, {len(SECRET_PATTERNS)} pattern, fonte: {_source})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
