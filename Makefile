.PHONY: dev dev-build dev-mobile test-backend test-backend-local test-frontend test-e2e eval eval-judge gate eval-multilingual eval-multilingual-report eval-seed-and-lint lint format seed seed-cluster seed-entities seed-graph clean logs perf-locust perf-k6 perf-all deploy-production pre-deploy-check smoke-test create-release install-offline

# ── Local Development ─────────────────────────────────────────────────────────
dev:
	docker compose up --watch

dev-build:
	docker compose up --build --watch

dev-mobile:
	cd apps/mobile && npx expo start --web

# ── Testing ───────────────────────────────────────────────────────────────────
test-backend:
	@if command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1 && \
		docker compose ps --status running --services 2>/dev/null | grep -qx backend; then \
		docker compose exec backend pytest tests/ -v; \
	else \
		$(MAKE) test-backend-local; \
	fi

test-backend-local:
	cd backend && uv run python -m pytest tests/ -v

test-frontend:
	cd frontend && bun run test

.PHONY: test-frontend-build
test-frontend-build:
	cd frontend && NEXT_PUBLIC_SITE_WIP=false bun run build:export
	cd frontend && NEXT_PUBLIC_SITE_WIP=true bun run build:export

test-e2e:
	cd frontend && bun run test:e2e

# ── Lint & Format ─────────────────────────────────────────────────────────────
lint:
	cd backend && uv run ruff check app/ tests/
	cd backend && uv run ruff format --check app/ tests/
	cd frontend && bun run lint

format:
	cd backend && uv run ruff format app/ tests/
	cd frontend && bun run format

# ── Data ──────────────────────────────────────────────────────────────────────
seed:
	HINDSIGHT_API_URL=http://localhost:8600 python3 scripts/seed_documents.py

seed-multilingual:
	HINDSIGHT_API_URL=http://localhost:8600 python3 scripts/seed_documents.py --multilingual

seed-cluster:
	python3 scripts/cluster_corpus.py

seed-entities:
	python3 scripts/extract_entities.py

seed-graph:
	python3 scripts/build_graph_view.py

seed-all: seed seed-cluster seed-entities seed-graph

install-offline:
	pip install -r requirements-offline.txt

# ── Performance Tests ──────────────────────────────────────────────────────────
PERF_USERS ?= 10
PERF_DURATION ?= 60
PERF_TARGET_HOST ?= http://localhost:8000

perf-locust:
	locust -f backend/tests/benchmark/locustfile.py --headless \
		-u $(PERF_USERS) -r 5 --run-time $(PERF_DURATION)s \
		--host $(PERF_TARGET_HOST)

perf-k6:
	K6_TARGET_HOST=$(PERF_TARGET_HOST) k6 run backend/tests/benchmark/k6_search.js

perf-all: perf-locust perf-k6

# ── RAG Evaluation ──────────────────────────────────────────────────────────
EVAL_BASE_URL ?= http://localhost:8000
EVAL_TIMEOUT ?= 15
EVAL_TOP_K ?= 10

eval-multilingual:
	EVAL_BASE_URL=$(EVAL_BASE_URL) EVAL_TIMEOUT=$(EVAL_TIMEOUT) EVAL_TOP_K=$(EVAL_TOP_K) \
		python3 docs/testing/eval/run_eval.py

eval-multilingual-report:
	@cat docs/testing/multilingual-eval-report.md

eval-seed-and-lint:
	EVAL_BASE_URL=$(EVAL_BASE_URL) EVAL_TIMEOUT=$(EVAL_TIMEOUT) EVAL_TOP_K=$(EVAL_TOP_K) \
		python3 docs/testing/eval/run_eval.py --seed-multilingual

# ── Deployment ───────────────────────────────────────────────────────────────
deploy-production:
	sh scripts/deploy-production.sh

pre-deploy-check:
	sh scripts/pre-deploy-check.sh

smoke-test:
	sh scripts/smoke-test.sh

create-release:
	sh scripts/create-release.sh

# ── Utilities ─────────────────────────────────────────────────────────────────
logs:
	docker compose logs -f

# ── Eval: Two-Layer Strategy ───────────────────────────────────────────────────
# Layer 1: Deterministic (CI-safe, no API keys needed)
#   - Runs every push; reports recall@k/MRR/NDCG for en/de/fr
#   - Translation accuracy (mock) across 30 test cases
#   - OCR benchmark (16 Mistral + Tesseract tests)
#   - EVAL_INFORMATIONAL=1 turns below-threshold into warning+artifact, not red
eval:  ## Run deterministic eval layer (CI-safe, no API keys needed)
	cd backend && uv run python -m pytest -c pyproject.toml ../docs/testing/eval/ -v --no-cov
	cd backend && uv run python -m pytest tests/integration/test_translation_accuracy.py -v -k "not RealModel" --no-cov
	cd backend && uv run python -m pytest tests/benchmark/ -k "not Live and not Reducto" -v --no-cov

# Layer 2: Judge (conditional on JUDGE_API_KEY; skips gracefully if absent)
#   - LLM-as-judge (DeepEval GEval + Anthropic) scores retrieval decision quality
#   - Cost-weighted: FN weighted 4x FP (missed relevant doc is expensive in legaltech)
#   - Per-category reporting; soft floor assert weighted >= 0.5
#   - Skips with warning when JUDGE_API_KEY not set
eval-judge:  ## Run judge eval layer (optional: set JUDGE_API_KEY or LOCAL_MODEL_BASE_URL)
	@cd backend && uv run python -m pytest -c pyproject.toml ../docs/testing/judge/ tests/unit/test_judge_provider.py -v --no-cov
#
# Judge layer wiring:
#
# 1) Best performance: set JUDGE_API_KEY → Anthropic Claude Sonnet 5.5 (or any
#    DeepEval‑supported provider).  The key is injected into the AnthropicJudge
#    class (see docs/testing/judge/anthropic_judge.py).  Example:
#        export JUDGE_API_KEY=sk-ant-...
#        make eval-judge
#
# 2) Zero‑cost CI‑safe fallback: set LOCAL_MODEL_BASE_URL → a running Ollama
#    server.  The judge fixture (test_retrieval_decision.py, test_query_quality.py)
#    uses DeepEval's OllamaModel wrapper when JUDGE_API_KEY is absent and
#    LOCAL_MODEL_BASE_URL is set.  Example:
#        export LOCAL_MODEL_BASE_URL=http://localhost:11434
#        make eval-judge        # no API key needed
#
# 3) Custom model (e.g. AdaL):  DeepEval accepts any model that implements the
#    DeepEvalBaseLLM interface.  To use your AdaL‑backed model:
#        • Subclass DeepEvalBaseLLM (or wrap your ModelClient) and set the
#          resulting object as the ``DEEPEVAL_CUSTOM_MODEL`` env var, or
#        • Export the model directly and set ``DEEPEVAL_MODEL_NAME``; DeepEval
#          will fall back to its default provider chain if the custom class is
#          detected.  Consult DeepEval's "Using Custom LLMs" guide for the exact
#          subclass signature required by GEval/AnswerRelevancyMetric.
#
#  Provider order of precedence:  JUDGE_API_KEY  >  LOCAL_MODEL_BASE_URL
#  (the Makefile target itself does not enforce order; the judge fixture's
#  ``_get_judge()`` function does — see docs/testing/judge/ test files).
#
#  To run with AdaL later this week, either:
#    • `export JUDGE_API_KEY=<your‑adal‑anthropic‑compatible‑key>`  (if AdaL
#      exports an Anthropic‑compatible endpoint), or
#    • `export LOCAL_MODEL_BASE_URL=http://localhost:11434`  (run Ollama with
#      your AdaL‑tuned model), or
#    • Implement a `DeepEvalBaseLLM` subclass for AdaL's client and export
#      it via the method described in DeepEval's custom‑LLM guide.

# Release gate: deterministic must pass first, then judge must clear threshold
gate:  ## Release gate: deterministic eval must pass, then judge must clear
	@make eval
	@make eval-judge
