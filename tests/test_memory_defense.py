"""P0.1 — HAL Memory Defense: tabella tipizzata redact|block (§05).

I campioni di secreto in questo file sono sintetici (test_ → escluso dal gate
CI, per convenzione dello scanner).
"""

import unittest

from gateway_core import (
    PII_PATTERNS,
    SECRET_PATTERNS,
    process_event_payload,
    redact_text,
)
from hal_secrets import (
    ACTION_BLOCK,
    BLOCK_TYPES,
    SECRET_DEFS,
    count_types,
    scan_secrets,
)

SAMPLES = {
    "openai": "sk-" + "a1b2c3d4e5f6g7h8i9j0k1l2m3n4",
    "anthropic": "sk-ant-" + "b1" * 15,
    "github_token": "ghp_" + "A1" * 18,
    "github_fine_grained": "github_pat_" + "Z9" * 12 + "_abc",
    "gitlab_token": "glpat-" + "x1" * 10,
    "aws_key": "AKIA" + "A1B2C3D4E5F6G7H8",
    "aws_session": "ASIA" + "A1B2C3D4E5F6G7H8",
    "slack_token": "xoxb-" + "123456789012" + "-abcdefghijklmnop",
    "google_api": "AIza" + "Sy" + "A" * 33,
    "google_oauth": "ya29." + "m1234567890abcdefABCDEF",
    "stripe_key": "sk_live_" + "abcdef1234567890ABCDEF",
    "sendgrid": "SG." + "aB3dEfGhIj" + "." + "x" * 40,
    "npm_token": "_npm_" + "a1" * 18,
    "pypi_token": "pypi-AgEIcHlwaS5vcmc" + "c" * 45,
    "docker_pat": "dckr_pat_" + "Ab3dEf12" * 3,
    "huggingface": "hf_" + "T" * 34,
    "vault_token": "hvs." + "c" * 44,
    "cloudflare": "v1." + "a1b2c3d4e5f6g7h8i9j0" + "." + "k" * 25,
    "okta": "SSW-" + "a1" * 18,
    "grafana": "glc_eyJ" + "v" * 44,
    "jwt": "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U",
    "credential_url": "postgres://alice:s3cretPass@db.internal:5432/prod",
    "basic_auth": "Authorization: Basic " + "dXNlcjpzZWNyZXQ=" * 2,
    "telegram_bot": "123456789:AA" + "HtL0-example-token-" + "X" * 14,
    "discord_bot": (
        "123456789012345678.abcdefghijklmnopqrstuvw.ABCDEFGHIJKLMNOPQRSTUVWXyza"
    ),
    "slack_app_token": ("xapp-1-A012BC3DEF-1234567890123-" + "abcdef0123456789" * 2),
    "slack_webhook": "hooks.slack.com/services/T00000000/B00000000/XXXXYYYYZZZZWWWWVVVVUUUU",
    "mailgun": "key-" + "a1" * 16,
    "twilio_api": "SK" + "a1" * 16,
    # concatenazione per non avere il letterale esatto nel blob (GitHub Push
    # Protection rileva il campione come chiave reale); a runtime è identico.
    "mailchimp": "3f2b8c1d4e5f6a7b8c9d0e1f2a3b4c5d" + "-us12",
    "twilio_sid": "AC" + "1" * 32,
    "square": "sqp-at-" + "a1" * 11,
    "shopify": "shpat_" + "a1b2c3d4e5f6g7h8i9j0k1l2" + "m3n4o5p6",
    "atlassian": "ATG" + "a1b2c3d4e5f6a7b8c9d0e1",
    "azure_account_key": "AccountKey=" + "A" * 44 + "==",
    "gcp_service_account": '{"type": "service_account", "project_id": "x"}',
    "api_token_kv": "api_key = '1234567890abcdefABCDEF'",
    "aws_secret": "aws_secret_access_key = " + "a1B2" * 10,
    "aws_presigned": "https://s3.amazonaws.com/x?X-Amz-Credential=AKIA...",
    "aliyun_key": "LTAI5tAbCdEf1234567890",
    "password": "password:Sup3rs3cr3t",
    "bearer_token": "bearer abcdef123456",
    "private_key": (
        "-----BEGIN RSA PRIVATE KEY-----\nMIIBOgIBAAJ...\n-----END RSA PRIVATE KEY-----"
    ),
}


def _placeholder(t: str) -> str:
    return "{{secret:%s}}" % t


# pattern che redigono solo un marcatore (non la riga intera): il frammento da
# far scomparire è il marcatore stesso
_DISAPPEAR: dict[str, str] = {
    "aws_presigned": "X-Amz-Credential",
    "gcp_service_account": '"service_account"',
}


class TestMemoryDefense(unittest.TestCase):
    def test_table_size(self) -> None:
        self.assertGreaterEqual(count_types(), 40)
        self.assertEqual(len(SECRET_DEFS), count_types())
        self.assertEqual(len(SECRET_PATTERNS), count_types())

    def test_actions_valid_and_block_set(self) -> None:
        for d in SECRET_DEFS:
            self.assertIn(d["action"], {"redact", "block"})
        self.assertEqual(
            {"private_key", "credential_url", "gcp_service_account"}, set(BLOCK_TYPES)
        )

    def test_every_type_redacts_its_sample(self) -> None:
        for t, sample in SAMPLES.items():
            with self.subTest(t=t):
                out = redact_text(sample)
                frag = _DISAPPEAR.get(t, sample.split("\n")[0][:24])
                self.assertNotIn(frag, out)
                self.assertIn(_placeholder(t), out)

    def test_scan_counts_without_modifying(self) -> None:
        text = f"k={SAMPLES['openai']} url={SAMPLES['credential_url']}"
        info = scan_secrets(text)
        self.assertGreaterEqual(info["hits"].get("openai", 0), 1)
        self.assertIn("credential_url", info["hits"])
        self.assertEqual(info["blocked"], ["credential_url"])
        self.assertIn("OpenAI API Key", info["labels"].values())
        self.assertIn("sk-", text)  # scan non muta

    def test_process_event_block_policy(self) -> None:
        processed = process_event_payload(
            {"note": f"uso {SAMPLES['private_key']}"},
            lambda _b, _c: 0.0,  # PII scan pulito
        )
        self.assertTrue(processed["secret_blocked"])
        self.assertEqual(processed["secret_blocked_types"], ["private_key"])
        self.assertTrue(processed["body_withheld"])
        self.assertIsNone(processed["redacted_body"])

    def test_process_event_redact_keeps_body(self) -> None:
        processed = process_event_payload(
            {"note": f"chiave {SAMPLES['openai']}"},
            lambda _b, _c: 0.0,
        )
        self.assertFalse(processed["secret_blocked"])
        self.assertFalse(processed["body_withheld"])
        self.assertIn("{{secret:openai}}", processed["redacted_body"])
        self.assertNotIn(SAMPLES["openai"], processed["redacted_body"])

    def test_backcompat_legacy_placeholders(self) -> None:
        raw = "Bearer abcdef1234567890 ; " + SAMPLES["openai"]
        out = redact_text(raw)
        self.assertIn("bearer {{secret:bearer_token}}", out)
        self.assertIn("{{secret:openai}}", out)
        out2 = redact_text("password=abc password:xyz")
        self.assertIn("password={{secret:password}}", out2)
        out3 = redact_text("ghp_" + "A1" * 18)
        self.assertIn("{{secret:github_token}}", out3)

    def test_benign_text_untouched(self) -> None:
        benign = (
            "il gateway usa sk-local come default; routing budget 100; "
            "redis://redis:6379; http://127.0.0.1:8091/mcp"
        )
        self.assertEqual(redact_text(benign), benign)
        self.assertEqual(scan_secrets(benign)["hits"], {})

    def test_specific_before_generic(self) -> None:
        # openai generico ingloberebbe sk-ant-…: il tipo più specifico vince
        info = scan_secrets(SAMPLES["anthropic"])
        self.assertIn("anthropic", info["hits"])
        self.assertNotIn("openai", info["hits"])
        out = redact_text(SAMPLES["anthropic"])
        self.assertIn(_placeholder("anthropic"), out)

    def test_pii_patterns_untouched(self) -> None:
        self.assertEqual(len(PII_PATTERNS), 3)


if __name__ == "__main__":
    unittest.main()
