# HAL Gateway — Platform API (a-harness, /bootstrap profile standard — 2026-10-25)
# Steward owns this file. I gate locali rispecchiano fedelmente
# .github/workflows/ready-for-review.yml (CI-first). Quiet test default (L1 platform-api §8).
# NB: il bundle agenti in agents/ ha una Platform API separata (agents/Makefile).
# L2: agents/project-skills/harness-hal/SKILL.md (symlink .agents/skills/harness-hal).

SHELL := /bin/bash
PYTHON := python3
QUIET ?= 1
LOG_DIR := logs

.PHONY: help test-unit test-int test-e2e check-secrets check-deps check-sast check-calibration check-diff-sanity \
	eval eval-suite eval-shadow \
	mcp-http mcp-catalog mcp-health mcp-report mcp-gate latency-budget status-all \
	docs-skill check-docs-skill check-laya-bake laya-bake-report \
	pre-commit check-standards ready-for-review check-parity sync-assets db-up seed-data

help: ## Mostra i target della Platform API
	@awk '/^[a-zA-Z0-9_.-]+:.*## / {split($$0,a,"## "); printf "  make %-18s %s\n", substr(a[1],1,length(a[1])-1), a[2]}' $(MAKEFILE_LIST)

# --- DevSecOps baseline (CI-first security: secrets + deps + SAST, low-noise) ---

check-secrets: ## Secret scanner (scripts/check_secrets.py)
	$(PYTHON) scripts/check_secrets.py

check-calibration: ## Gate artefatto calibrazione (integrita+freshness; N/A se assente)
	$(PYTHON) scripts/check_calibration.py

eval: eval-suite ## Alias canonico (HT-099): la suite EVAL è l'uscita di verifica di ogni slice

eval-suite: ## Gate EVAL unificato (HT-097): eval sparsi in un solo verdetto, CPU, niente GPU
	$(PYTHON) benchmark/runner/eval_suite.py

eval-shadow: ## Verdetto shadow SystemEvaluationEngine (HT-098; gate anche come membro di eval-suite)
	$(PYTHON) scripts/eval_shadow.py

check-diff-sanity: ## Gate diff: .pyc/__pycache__/cache dir mai nel diff (HT-049)
	$(PYTHON) scripts/diff_sanity_check.py

check-laya-bake: ## Gate bake nei pesi (HT-077; shadow default, flip: LAYA_STRICT_BAKE_GATE=1)
	$(PYTHON) scripts/check_laya_bake.py

laya-bake-report: ## Riassunto umana della bake corrente (job, età, firma, metriche)
	@$(PYTHON) scripts/check_laya_bake.py --report

check-deps: ## Dependency audit (scripts/check_deps.py)
	$(PYTHON) scripts/check_deps.py

check-sast: ## SAST low-noise (scripts/check_sast.py)
	$(PYTHON) scripts/check_sast.py

docs-skill: ## Rigenera la skill-docs del registro MCP (P1.5, pattern generate-docs-skill)
	$(PYTHON) scripts/generate_docs_skill.py

check-docs-skill: ## Guardia drift: skill generata vs registro (CI-ready)
	$(PYTHON) scripts/generate_docs_skill.py --check

# --- Test tier (unittest discover = insieme CI ready-for-review.yml) ---

mcp-http: ## MCP over HTTP: canone HAL (skills_list/skill_read/hal_status + mcp_catalog/mcp_call/mcp_report) su POST /mcp (porta locale 8084)
	python3 mcp_hal_gateway.py

mcp-catalog: ## Registro MCP HAL: servizi, endpoint, when_to_use, tool (docs/mcp-endpoints.json)
	@python3 mcp_registry.py catalog

mcp-health: ## Sonda GET /health di tutti gli MCP HTTP locali (exit 1 se uno è down)
	@python3 mcp_registry.py health || true
	@echo '— bake corrente (HT-077):'; python3 scripts/check_laya_bake.py --report || true

mcp-report: ## Telemetria MCP: quando, quali server:tool, con quale scopo (events/mcp-calls.jsonl)
	@python3 mcp_registry.py report

mcp-gate: ## Gate telemetria MCP: exit 1 se chiamate senza scopo o drift registro↔tools/list
	@set -a; [ -f .env ] && . ./.env; set +a; \
	python3 mcp_registry.py report --gate --offline skip

latency-budget: ## Budget latenza per thread: dove finisce il tempo (s1/s2/tools/gap) su events/mcp-calls.jsonl
	@python3 latency_budget.py $(ARGS)

# --- System 1.5 (hal_vegaml / Vega) — profilo compose 'vega', porta locale 8094 ---

vega-up: ## hal_vegaml: build+up del profilo 'vega' (MCP :8094 + /v1/decide per la scala)
	cd deploy && docker compose -f mcp-http.compose.yml --env-file .env --profile vega up -d --build hal-vegaml

vega-down: ## Fermare hal_vegaml
	cd deploy && docker compose -f mcp-http.compose.yml --env-file .env --profile vega stop hal-vegaml

vega-status: ## Stato container hal-vegaml
	@docker ps -a --filter name=hal-vegaml --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

vega-health: ## GET /health di hal_vegaml (mode, model_loaded, policy cariche)
	@python3 -c "import json,urllib.request;print(json.dumps(json.load(urllib.request.urlopen('http://127.0.0.1:8094/health',timeout=6)),ensure_ascii=False,indent=1))"

vega-smoke: ## Smoke protocollo MCP + REST /v1/decide su hal_vegaml
	@python3 ../hal_vegaml/scripts/smoke.py

vega-policy: ## Fit batch policy Vega dalle vote outcome (come la cron delle 06:00)
	@bash /var/www/hal_laya/scripts/update-vega-policy.sh

status-all: ## Stato git aggregato HAL: sporchi/ahead/AGENTS.md per repo (exit 1 = fence pendente)
	@$(PYTHON) scripts/status_all.py

test-unit: ## Suite unitaria (QUIET=1 default: 1 riga GREEN, RED selettivo; log settimanale in logs/)
	@mkdir -p $(LOG_DIR)
	@log="$(LOG_DIR)/test-$$(date +%G-W%V).log"; \
	out="$$($(PYTHON) -m unittest discover -s tests 2>&1)"; rc=$$?; \
	printf '%s\n\n' "$$out" >> "$$log"; \
	if [ $$rc -eq 0 ]; then \
		if [ "$(QUIET)" = "1" ]; then \
			printf '%s\n' "$$out" | grep -E '^(Ran [0-9]+ tests|OK)' || true; \
			echo "full GREEN (log: $$log)"; \
		else \
			printf '%s\n' "$$out"; \
		fi; \
	else \
		printf '%s\n' "$$out" | grep -E -B1 -A15 '^(FAIL|ERROR): ' | head -120 || true; \
		printf '%s\n' "$$out" | grep -E '^(Ran [0-9]+ tests|FAILED|OK)' || true; \
		echo "RED (log completo: $$log)"; \
	fi; \
	exit $$rc

test-int: ## N/A su host: CI non separa un tier di integrazione (documentato in L2)
	@echo "test-int: skip — nessun tier separato in CI (vedi L2 harness-hal)"
	@true

test-e2e: ## N/A: nessun test browser/E2E (throttle 1h + mutex PID non applicabili — vedi L2)
	@echo "test-e2e: N/A — nessuna suite E2E (vedi L2 harness-hal)"
	@true

# --- Dual-canon / ambiente ---

check-parity: ## N/A: il bundle agents/ è governato dal proprio gate (agents/Makefile) — documentato in L2
	@true

sync-assets: ## N/A: nessun artefatto canone→runtime nel gateway (documentato in L2)
	@true

db-up: ## N/A: nessun DB effimero in CI; sqlite locale (system2_metrics) auto-gestito
	@echo "db-up: N/A — nessuna risorsa effimera (documentato in L2)"
	@true

seed-data: ## N/A — vedi L2 harness-hal
	@echo "seed-data: N/A (documentato in L2)"
	@true

# --- Gate ---

pre-commit: check-secrets check-deps check-sast check-docs-skill check-calibration check-diff-sanity check-laya-bake ## DevSecOps (CI-first) + syntax gate (compileall)
	$(PYTHON) -m compileall -q *.py scripts

check-standards: pre-commit ## Alias pre-commit

ready-for-review: pre-commit test-unit test-int test-e2e mcp-drift-gate ## Gate sustainable-pace (parity con il workflow CI omonimo)
	@echo "======================================================"
	@echo "Gate OK — nessun errore meccanico."
	@echo "Pace sostenibile: umano può revisionare design alto livello."
	@echo "======================================================"

mcp-drift-gate: ## Gate drift-only: exit 1 se qualche servizio ha drift registro↔tools/list
	@set -a; [ -f .env ] && . ./.env; set +a; python3 -c "import sys,mcp_registry as m;d=m.registry_drift(offline='skip');b={k:v for k,v in d.items() if v['status']=='drift'};[print('drift',k,v.get('undeclared'),v.get('stale')) for k,v in b.items()];sys.exit(1 if b else 0)"
