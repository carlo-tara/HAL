#!/usr/bin/env python3
"""Promemoria una-tantum: valutare chiusura dei residui aperti nel ToDo HAL.

Voce voluta dal proprietario (2026-11-30, HT-026): dopo le chiusure HT-016/HT-024
del ciclo restano voci #human/#policy aperte. Il reminder parte da cron il
lunedì successivo (2026-12-07 09:00) e la riga cron si auto-elimina dopo
l'invio; il marcatore «Scadenza: 2026-12-07» su HT-026 in ToDo.md copre invece
il digest giornaliero `hal-todo-deadline` (cron --from-zed, stesso transport).

Uso:
  python3 scripts/residui-reminder.py --dry-run       # anteprima, zero rete
  python3 scripts/residui-reminder.py                 # invio reale via SMTP
  python3 scripts/residui-reminder.py --install-cron  # installa la riga cron
                                                        # one-shot (idempotente)

Le voci elencate sono scansionate da ToDo.md a runtime (header aperti con tag
#human/#policy, escluso HT-026 stesso), quindi il testo resta vero anche se il
backlog cambia prima della scadenza.

Mail: stessa sede del transport già in uso (todo_deadline_mail.py di
hal_system2, LOCAL_SMTP_* dal suo .env; MAIL_TO di default del progetto).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TODO = REPO / "ToDo.md"
CRON_MARKER = "hal-residui-reminder"
CRON_LINE = (
    "0 9 7 12 * /usr/bin/python3 "
    f"{REPO / 'scripts' / 'residui-reminder.py'} ; "
    "( crontab -l | grep -v "
    f"{CRON_MARKER} | crontab - ) # {CRON_MARKER}"
)

HS2_SCRIPTS = Path("/var/www/hal_system2/scripts")
HS2_ENV = Path("/var/www/hal_system2/.env")

OPEN_ITEM = re.compile(r"^- \[ \] `(HT-\d+)` — (.*)$")
TAG = re.compile(r"`#(human|policy)`")


def scan_residui() -> list[tuple[str, str, str]]:
    """Header aperti #human/#policy di ToDo.md: (id, tag, titolo breve)."""
    out: list[tuple[str, str, str]] = []
    for line in TODO.read_text(encoding="utf-8").splitlines():
        m = OPEN_ITEM.match(line)
        if not m or m.group(1) == "HT-026":
            continue
        tags = TAG.findall(m.group(2))
        if not tags:
            continue
        title = re.sub(r"`", "", m.group(2)).split("·")[0]
        title = re.sub(r"\s*#\w+", "", title).strip()
        out.append((m.group(1), "#" + tags[0], title[:110]))
    return out


def build_mail(residui: list[tuple[str, str, str]]) -> tuple[str, str]:
    righe = "\n".join(f"- `{h}` ({t}) — {d}" for h, t, d in residui)
    ids = "/".join(h.replace("HT-", "") for h, _, _ in residui)
    subject = f"[HAL] Promemoria: valutare chiusura residui ToDo (HT-{ids.replace('/', '/HT-')})"
    body = f"""Promemoria HAL Gateway (chiusione ciclo 2026-11-30: HT-016 + HT-024).

Voci residue aperte in ToDo.md da valutare per chiudere o riaprire a ciclo:

{righe}

Backlog: {TODO}
Se la riga cron {CRON_MARKER} è ancora presente dopo questo invio,
l'auto-eliminazione è fallita: controlla la cron di sistema o reinstalla con
--install-cron.

— scripts/residui-reminder.py via cron ({CRON_MARKER})
"""
    return subject, body


def install_cron() -> None:
    current = subprocess.run(
        ["crontab", "-l"], capture_output=True, text=True, check=False
    ).stdout
    if CRON_MARKER in current:
        print(f"riga cron {CRON_MARKER} già presente: nessuna modifica")
        return
    subprocess.run(
        ["crontab", "-"], input=current + CRON_LINE + "\n", text=True, check=True
    )
    print(
        f"installata riga one-shot {CRON_MARKER} (2026-12-07 09:00, si auto-elimina dopo l'invio)"
    )


def main() -> None:
    argv = sys.argv[1:]
    if "--install-cron" in argv:
        install_cron()
        return
    residui = scan_residui()
    subject, body = build_mail(residui)
    dry = "--dry-run" in argv
    if dry:
        print(body)
        print("(dry-run: nessuna mail inviata)")
        return
    if not HS2_SCRIPTS.is_dir() or not HS2_ENV.is_file():
        raise SystemExit("hal_system2 non raggiungibile (scripts/ o .env mancanti)")
    sys.path.insert(0, str(HS2_SCRIPTS))
    # Import a runtime: lo script vive fuori dal path statico del repo.
    from todo_deadline_mail import (  # pyright: ignore[reportMissingImports]
        load_env_file,
        send_mail,
    )

    load_env_file(HS2_ENV)
    send_mail(body=body, subject=subject, dry_run=False)
    print(
        f"inviate {len(residui)} voci residue a {__import__('os').environ.get('LOCAL_SMTP_USER', '?')}"
    )


if __name__ == "__main__":
    main()
