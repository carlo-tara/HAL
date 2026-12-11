"""HAL Memory Defense — tabella pattern segreti condivisa (§05, gate CI, registro).

Motivazione: la difesa anti-segreto del gateway (`gateway_core.py` §05) e lo
scanner CI (`scripts/check_secrets.py`) mantenevano due liste separate, corte e
non allineate (6 e 4 pattern). Questo modulo è la fonte unica: tabella di
pattern tipizzati con azione **redact|block** (ispirata alla Memory Defense di
Hindsight, MIT `github.com/hindsightai/hindsight`: ~45 pattern, esito tipizzato
per tipo — «rediga e trattieni» o «blocca prima dello storage»).

Contratto:
- stdlib-only, nessuna dipendenza (importabile dal gate CI e dal gateway);
- `redact_text(text)` oscura ogni match con il placeholder tipizzato
  `{{secret:<type>}}` (invariante di compatibilità con i log esistenti; i due
  placeholder storici con prefisso — `bearer …` e `password=…` — restano tali);
- `scan_secrets(text)` NON modifica il testo: conta i match per tipo e
  restituisce i tipi con azione `block` (credenziale grezza → il body non va
  mai persistito, solo i metadati dell'evento);
- l'ordine di tabella conta: chiave privata e URL con credenziali prima di
  tutto (possono contenere sotto-stringhe altrui), poi i provider specifici,
  infine i generici (jwt → bearer → kv → password): la prima sub che vince
  consuma il segmento.

Nota auto-sicurezza: i regex di questa tabella sono scritti per non
auto-matchare sul proprio sorgente (la classe tra `[` e `]` interrompe le
sequenze), e lo scanner di progetto esclude comunque questo file.
"""

from __future__ import annotations

import re

# azione: "redact" (oscura e continua) | "block" (body mai trattenuto)
ACTION_REDACT = "redact"
ACTION_BLOCK = "block"

# (type, label umana per lo scanner, regex, placeholder di redazione, azione)
_SECRET_DEFS: list[tuple[str, str, str, str, str]] = [
    # --- credenziali grezze: blocco (mai nel body) ---
    (
        "private_key",
        "Private Key",
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
        "{{secret:private_key}}",
        ACTION_BLOCK,
    ),
    (
        "credential_url",
        "URL con credenziali",
        r"[A-Za-z][A-Za-z0-9+.\-]*://[^:/\s\"']+:[^@\s/\"']+@[^\s/\"']+",
        "{{secret:credential_url}}",
        ACTION_BLOCK,
    ),
    (
        "gcp_service_account",
        "GCP service account JSON",
        r'"type"\s*:\s*"service_account"',
        "{{secret:gcp_service_account}}",
        ACTION_BLOCK,
    ),
    # --- provider AI (chiavi specifiche prima dei generici) ---
    (
        "anthropic",
        "Anthropic API Key",
        r"sk-ant-[A-Za-z0-9\-_]{20,}",
        "{{secret:anthropic}}",
        ACTION_REDACT,
    ),
    (
        "stripe_key",
        "Stripe key",
        r"[rs]k_(?:live|test)_[0-9a-zA-Z]{20,}",
        "{{secret:stripe_key}}",
        ACTION_REDACT,
    ),
    (
        "openai",
        "OpenAI API Key",
        r"sk-(?!ant-|live_|test_)[A-Za-z0-9\-_]{20,}",
        "{{secret:openai}}",
        ACTION_REDACT,
    ),
    (
        "huggingface",
        "Hugging Face token",
        r"hf_[A-Za-z0-9]{30,}",
        "{{secret:huggingface}}",
        ACTION_REDACT,
    ),
    # --- GitHub / GitLab / CI ---
    (
        "github_token",
        "GitHub token (legacy)",
        r"gh[pousr]_[A-Za-z0-9]{36}",
        "{{secret:github_token}}",
        ACTION_REDACT,
    ),
    (
        "github_fine_grained",
        "GitHub fine-grained PAT",
        r"github_pat_[A-Za-z0-9_]{22,}",
        "{{secret:github_fine_grained}}",
        ACTION_REDACT,
    ),
    (
        "gitlab_token",
        "GitLab PAT",
        r"glpat-[A-Za-z0-9_\-]{20}",
        "{{secret:gitlab_token}}",
        ACTION_REDACT,
    ),
    # --- cloud ---
    (
        "aws_key",
        "AWS Access Key ID",
        r"AKIA[0-9A-Z]{16}",
        "{{secret:aws_key}}",
        ACTION_REDACT,
    ),
    (
        "aws_session",
        "AWS Session Key ID",
        r"ASIA[0-9A-Z]{16}",
        "{{secret:aws_session}}",
        ACTION_REDACT,
    ),
    (
        "aws_secret",
        "AWS Secret Access Key",
        r"(?i)aws_secret_access_key\s*[:=]\s*['\"]?[A-Za-z0-9/+=]{40}",
        "{{secret:aws_secret}}",
        ACTION_REDACT,
    ),
    (
        "aws_presigned",
        "AWS pre-signed URL",
        r"(?i)[?&]X-Amz-Credential=[^&\s\"']+",
        "{{secret:aws_presigned}}",
        ACTION_REDACT,
    ),
    (
        "azure_account_key",
        "Azure Storage AccountKey",
        r"(?i)accountkey\s*=\s*[A-Za-z0-9+/=]{40,}",
        "{{secret:azure_account_key}}",
        ACTION_REDACT,
    ),
    (
        "aliyun_key",
        "Aliyun AccessKey ID",
        r"LTAI[A-Za-z0-9]{12,22}",
        "{{secret:aliyun_key}}",
        ACTION_REDACT,
    ),
    # --- SaaS / messaging / payment ---
    (
        "slack_token",
        "Slack token",
        r"xox[baprs]-[A-Za-z0-9\-]{10,}",
        "{{secret:slack_token}}",
        ACTION_REDACT,
    ),
    (
        "slack_app_token",
        "Slack app-level token",
        r"xapp-[0-9A-Z]+-[A-Za-z0-9]+-[A-Za-z0-9]+-[a-f0-9]{32,}",
        "{{secret:slack_app_token}}",
        ACTION_REDACT,
    ),
    (
        "slack_webhook",
        "Slack webhook",
        r"hooks\.slack\.com/services/T[A-Za-z0-9]+/B[A-Za-z0-9]+/[A-Za-z0-9]+",
        "{{secret:slack_webhook}}",
        ACTION_REDACT,
    ),
    (
        "discord_bot",
        "Discord bot token",
        r"[0-9]{17,19}\.[A-Za-z0-9_\-]{23}\.[A-Za-z0-9_\-]{27,}",
        "{{secret:discord_bot}}",
        ACTION_REDACT,
    ),
    (
        "telegram_bot",
        "Telegram bot token",
        r"\b\d{8,10}:AA[A-Za-z0-9_\-]{33}(?![A-Za-z0-9_\-])",
        "{{secret:telegram_bot}}",
        ACTION_REDACT,
    ),
    (
        "google_api",
        "Google API key",
        r"AIza[0-9A-Za-z_\-]{35}",
        "{{secret:google_api}}",
        ACTION_REDACT,
    ),
    (
        "google_oauth",
        "Google OAuth token",
        r"ya29\.[A-Za-z0-9_\-]{20,}",
        "{{secret:google_oauth}}",
        ACTION_REDACT,
    ),
    (
        "stripe_key",
        "Stripe key",
        r"[rs]k_(?:live|test)_[0-9a-zA-Z]{20,}",
        "{{secret:stripe_key}}",
        ACTION_REDACT,
    ),
    (
        "sendgrid",
        "SendGrid key",
        r"SG\.[A-Za-z0-9_\-]{6,}\.[A-Za-z0-9_\-]{16,}",
        "{{secret:sendgrid}}",
        ACTION_REDACT,
    ),
    (
        "mailgun",
        "Mailgun key",
        r"key-[0-9a-f]{32}",
        "{{secret:mailgun}}",
        ACTION_REDACT,
    ),
    (
        "mailchimp",
        "Mailchimp key",
        r"[0-9a-f]{32}-us[0-9]{1,2}",
        "{{secret:mailchimp}}",
        ACTION_REDACT,
    ),
    (
        "twilio_sid",
        "Twilio Account SID",
        r"AC[a-f0-9]{32}",
        "{{secret:twilio_sid}}",
        ACTION_REDACT,
    ),
    (
        "twilio_api",
        "Twilio API key",
        r"SK[a-z0-9]{32}\b",
        "{{secret:twilio_api}}",
        ACTION_REDACT,
    ),
    (
        "square",
        "Square access token",
        r"sqp[a-z0-9\-]{0,4}-[A-Za-z0-9_\-]{22}",
        "{{secret:square}}",
        ACTION_REDACT,
    ),
    (
        "shopify",
        "Shopify access token",
        r"shp(?:at|ca|pa|id)_[A-Za-z0-9]{32}",
        "{{secret:shopify}}",
        ACTION_REDACT,
    ),
    (
        "atlassian",
        "Atlassian token",
        r"ATG[0-9a-f]{22}",
        "{{secret:atlassian}}",
        ACTION_REDACT,
    ),
    (
        "okta",
        "Okta API token",
        r"SSW-[A-Za-z0-9_\-]{32,}",
        "{{secret:okta}}",
        ACTION_REDACT,
    ),
    (
        "cloudflare",
        "Cloudflare API token",
        r"v1\.[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}",
        "{{secret:cloudflare}}",
        ACTION_REDACT,
    ),
    (
        "grafana",
        "Grafana service-account token",
        r"glc_[A-Za-z0-9+/=_\-]{40,}",
        "{{secret:grafana}}",
        ACTION_REDACT,
    ),
    # --- package registry / infra ---
    (
        "npm_token",
        "npm token",
        r"_npm_[A-Za-z0-9]{36}",
        "{{secret:npm_token}}",
        ACTION_REDACT,
    ),
    (
        "pypi_token",
        "PyPI token",
        r"pypi-AgEIcHlwaS5vcmc[A-Za-z0-9_\-]{40,}",
        "{{secret:pypi_token}}",
        ACTION_REDACT,
    ),
    (
        "docker_pat",
        "Docker Hub PAT",
        r"dckr_pat_[A-Za-z0-9_\-]{20,}",
        "{{secret:docker_pat}}",
        ACTION_REDACT,
    ),
    (
        "vault_token",
        "HashiCorp Vault token",
        r"hvs\.[A-Za-z0-9_\-]{40,}",
        "{{secret:vault_token}}",
        ACTION_REDACT,
    ),
    # --- token generici (dopo i specifici: la sub segue l'ordine tabella) ---
    (
        "jwt",
        "JWT",
        r"eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}",
        "{{secret:jwt}}",
        ACTION_REDACT,
    ),
    (
        "bearer_token",
        "Bearer token",
        r"bearer\s+[A-Za-z0-9_\-\.]{10,}",
        "bearer {{secret:bearer_token}}",
        ACTION_REDACT,
    ),
    (
        "basic_auth",
        "Basic Authorization",
        r"(?i)authorization\s*:\s*basic\s+[A-Za-z0-9+/=]{8,}",
        "{{secret:basic_auth}}",
        ACTION_REDACT,
    ),
    (
        "api_token_kv",
        "Credential in chiaro (chiave/valore)",
        r"(?i)\b(?:api[_-]?key|apikey|access[_-]?token|auth[_-]?token|"
        r"client[_-]?secret|secret[_-]?key|private[_-]?token)\b\s*[:=]\s*"
        r"['\"]?[A-Za-z0-9_\-+/=.]{16,}",
        "{{secret:api_token_kv}}",
        ACTION_REDACT,
    ),
    (
        "password",
        "Password in chiaro",
        r"password\s*[:=]\s*[^\s]+",
        "password={{secret:password}}",
        ACTION_REDACT,
    ),
]

# tabella macchina-leggibile (fonte per gate, scanner, futuri sidecar)
SECRET_DEFS: list[dict[str, str]] = [
    {"type": t, "label": label, "pattern": rx, "placeholder": ph, "action": action}
    for t, label, rx, ph, action in _SECRET_DEFS
]

# compatibilità §05: lista (pattern, placeholder) nello stile storico
SECRET_PATTERNS: list[tuple[str, str]] = [
    (d["pattern"], d["placeholder"]) for d in SECRET_DEFS
]

# I tipi «generici a forma libera» (bearer nudo, Authorization: Basic, coppie
# chiave/valore, password:) presidiano la redaction runtime ma non il gate CI:
# su sorgenti e documenti producono falsi positivi (annotazioni
# `password: Optional[str]`, esempi di CLI, snippet venduti). Il gate usa solo
# i pattern «hard token» caratteristici.
_SCAN_OFF: frozenset[str] = frozenset(
    {"bearer_token", "basic_auth", "api_token_kv", "password"}
)

GATE_DEFS: list[dict[str, str]] = [d for d in SECRET_DEFS if d["type"] not in _SCAN_OFF]

BLOCK_TYPES: frozenset[str] = frozenset(
    d["type"] for d in SECRET_DEFS if d["action"] == ACTION_BLOCK
)

_LABELS: dict[str, str] = {d["type"]: d["label"] for d in SECRET_DEFS}

# IGNORECASE come il redact_text storico; DOTALL per le chiavi private multiriga
_COMPILED: list[tuple[re.Pattern[str], str, str]] = [
    (re.compile(d["pattern"], re.IGNORECASE | re.DOTALL), d["placeholder"], d["type"])
    for d in SECRET_DEFS
]


def redact_text(text: str) -> str:
    """Applica la tabella per oscurare segreti e credenziali prima della scrittura in log."""
    redacted = text
    for pattern, placeholder, _type in _COMPILED:
        redacted = pattern.sub(placeholder, redacted)
    return redacted


def scan_secrets(text: str) -> dict[str, object]:
    """Conta i match per tipo senza modificare il testo; evidenzia i tipi da blocco.

    Ritorna {"hits": {type: n}, "blocked": [type…], "labels": {type: label}}.
    Il body di un evento con almeno un tipo in `blocked` non va persistito.
    """
    hits: dict[str, int] = {}
    for pattern, _placeholder, stype in _COMPILED:
        n = len(pattern.findall(text))
        if n:
            hits[stype] = n
    blocked = sorted(t for t in hits if t in BLOCK_TYPES)
    return {
        "hits": hits,
        "blocked": blocked,
        "labels": {t: _LABELS[t] for t in hits},
    }


def count_types() -> int:
    """Quanti tipi di segreto presidia la tabella (usato da gate, report e test)."""
    return len(SECRET_DEFS)
