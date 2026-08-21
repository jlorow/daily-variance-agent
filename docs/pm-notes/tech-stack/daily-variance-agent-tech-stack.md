# Daily Variance Agent — Tech Stack Decision Document
*(Generated using the web-app architect template's decision methodology, adapted to this PRD's actual stack — Python/ADK/ClickHouse/Streamlit, not Next.js)*

---

## 1. Summary

- **Agent framework is locked**: Google Cloud ADK (`google-adk==0.27.1`) — stateful, single-purpose agent, not a general chatbot.
- **LLM provider is locked to Gemini Enterprise Agent Platform**, but the *specific model ID is intentionally unresolved* — PRD mandates re-verifying against Model Garden at implementation time rather than hardcoding (Gemini 2.5 Pro/Flash retire Oct 16, 2026).
- **Analytics engine is ClickHouse Cloud**, accessed exclusively through its managed MCP server — no direct DB driver, no ORM.
- **No traditional backend framework** in the Next.js sense — a lightweight FastAPI/Flask wrapper serves the ADK agent over HTTP; PRD hasn't picked between the two.
- **Frontend is Streamlit**, confirmed (no longer either/or with React) — file upload, report viewer, chat interface.
- **Hosting is Cloud Run (primary)**, with Agent Engine kept alive as a smoke-tested fallback via `google-cloud-aiplatform[agent_engines,adk]>=1.101.0`.
- **Data ingestion** runs through Google Cloud Storage + Cloud Functions, parsing CSV/PDF/JSON into three ClickHouse tables (`daily_actuals`, `crew_time`/`shooting_schedule`, `production_benchmarks`).
- **No CMS, no subscriptions/billing, no multi-tenant auth** — this is a single-agent hackathon tool, not a content or SaaS product. Both are correctly N/A.
- **Notifications** go through Slack Webhook API; output also exposed via a REST endpoint for call-sheet software.
- **Security constraints are explicit and non-negotiable**: Google Cloud IAM for access control, no PII in LLM prompts (anonymized crew IDs/roles only).
- **Two concrete operational gotchas must be engineered in from day one**: hourly MCP token refresh, 15-minute ClickHouse idle timeout, plus mandatory query guardrails (`max_execution_time`, `max_result_rows`, `max_result_rows_to_read`).
- **Biggest unresolved technical risk**: whether `google-adk==0.27.1` and `google-cloud-aiplatform[agent_engines,adk]` coexist cleanly — PRD flags this as unconfirmed, pending a real smoke test in Story 1.2.

---

## 2. Decision Table

| Section | Status | Choice(s) | Reason |
|---|---|---|---|
| Agent Framework | **Selected** | Google Cloud ADK, pinned `google-adk==0.27.1` | Locked in PRD §7.1; core to the hackathon track (Google Cloud x ClickHouse). |
| LLM / Reasoning Layer | **Needs Choice** | Gemini Enterprise Agent Platform — exact model TBD | PRD explicitly defers the model ID to implementation time; do not hardcode from any static doc. |
| Analytics Engine | **Selected** | ClickHouse Cloud via managed MCP server | Confirmed available; resolves PRD §12 Q1. |
| MCP Integration | **Selected** | ClickHouse managed MCP, dynamic schema introspection over hardcoded SQL | Query guardrails + token refresh + idle-timeout handling required from the start. |
| Data Ingestion / ETL | **Selected** | Google Cloud Storage + Cloud Functions | Parses CSV/PDF/JSON into ClickHouse (`daily_actuals`, `crew_time`, `scene_status`). |
| Agent HTTP Wrapper | **Needs Choice** | FastAPI *or* Flask (lightweight wrapper around ADK agent) | PRD names both as acceptable; no final pick recorded. |
| Hosting / Deployment | **Selected** | Cloud Run (primary); Agent Engine smoke-tested as fallback | More mature, container-testable locally, fewer moving parts for a time-boxed hackathon. |
| Frontend | **Selected** | Streamlit | Confirmed in v1.1 — file upload, report viewer, chat interface. |
| Notifications | **Selected** | Slack Webhook API | Report distribution to producer. |
| Output Integration | **Selected** | REST endpoint (revised recommendations) + PDF/JSON report | Consumed by call-sheet software and human readers. |
| Security / Privacy | **Selected** | Google Cloud IAM; no PII in LLM prompts, anonymized crew IDs/roles only | Non-functional requirement, non-negotiable. |
| Dependency Pins | **Needs Choice** | `google-adk==0.27.1` (locked), `mcp==1.x` (exact patch TBD), `google-cloud-aiplatform[agent_engines,adk]>=1.101.0` | Patch version and cross-package compatibility not yet confirmed — Story 1.2 blocker. |
| CI/CD & Release | **Needs Choice** | Not specified in PRD | No pipeline named; template default (GitHub Actions) is a reasonable low-risk fill-in. |
| Observability / Logging | **Needs Choice** | Not specified in PRD | No crash/error-tracking tool named for the Python/Cloud Run side. |
| Testing (dependency smoke test) | **Needs Choice** | Real install/import evidence required for ADK + aiplatform coexistence | PRD flags this explicitly as unresolved (§10 risks table). |
| Media/File Upload | **Selected** | CSV/PDF/JSON upload via Streamlit → GCS | F1 requirement. |
| Realtime / Chat (stretch) | **Optional** | Voice/chat follow-up queries (F5) | Explicitly a stretch goal, not MVP. |
| Historical Benchmarking (stretch) | **Optional** | Synthetic seed data, 3–5 mock productions (F6) | Explicitly a stretch goal, not MVP. |
| CMS Integration | **N/A** | — | No editorial/marketing content or non-technical editors in this PRD. |
| Subscriptions / Billing | **N/A** | — | Single hackathon tool, no paid tiers. |
| Multi-tenant Auth / Roles | **N/A** | — | No user signup/login system described; access is IAM-gated, not app-level auth. |
| i18n / a11y | **N/A** | — | Not mentioned in PRD; single-locale internal tool. |
| Search | **N/A** | — | Not a discovery/content product. |
| LLM Token Accounting (ledger) | **N/A** | — | No per-user billing/usage-limit system; this is an internal single-agent tool, not a metered product. |

---

## 3. Follow-up Questions

**id: gemini-model-pin**
- *Why it matters:* The reasoning/report-generation quality and cost profile depend entirely on which Gemini model is wired in; PRD deliberately left this open to avoid shipping a soon-to-be-retired model.
- *Options:* Gemini 3.1 Pro (highest reasoning) / Gemini 3.7 Flash (positioned for coding/agentic use, released Aug 13 2026) / verify live at implementation time
- *Default:* Verify against Model Garden immediately before Story 1.2 begins; do not pre-commit in this document.
- *Tradeoffs:* Pro = stronger multi-step reasoning, higher latency/cost; Flash = faster/cheaper, may need more prompt scaffolding for the analytical reasoning steps.
- *My recommendation:* Confirm live, but default toward the Flash-tier "agentic" model given the <30s latency requirement (§6) — fall back to Pro only if Flash under-performs on the variance-reasoning steps in testing.

**id: agent-http-framework**
- *Why it matters:* PRD names FastAPI or Flask as acceptable for wrapping the ADK agent on Cloud Run; this determines async support, typing/validation ergonomics, and boilerplate.
- *Options:* FastAPI / Flask
- *Default:* FastAPI
- *Tradeoffs:* FastAPI gives native async (useful for MCP calls + Gemini streaming) and Pydantic validation for free; Flask is simpler/more familiar but needs extra libraries for async and schema validation.
- *My recommendation:* FastAPI — the async I/O pattern (MCP queries, LLM calls) fits its model better than Flask's default sync-first design.

**id: mcp-patch-version**
- *Why it matters:* `mcp==1.x` is pinned only to major version; an incompatible patch could break tool-calling against ClickHouse's managed MCP server.
- *Options:* Pin to latest stable 1.x at Story 1.2 time / pin to whatever version ClickHouse's docs recommend explicitly
- *Default:* Pin to the exact patch ClickHouse's MCP documentation currently recommends, then freeze it.
- *Tradeoffs:* Latest-stable maximizes compatibility with current MCP server behavior but risks drift; a docs-recommended pin is more conservative and less likely to surprise.
- *My recommendation:* Use ClickHouse's documented-compatible version, recorded explicitly in Story 1.2 — don't leave it floating.

**id: adk-aiplatform-coexistence**
- *Why it matters:* PRD flags this as the top unresolved technical risk (§10) — if `google-adk` and `google-cloud-aiplatform[agent_engines,adk]` conflict, the Agent Engine fallback path is dead on arrival.
- *Options:* Run the smoke test early (before other Story 1.2 work) / defer until Agent Engine fallback is actually needed
- *Default:* Run it first, before building on top of either package.
- *Tradeoffs:* Testing early costs a small amount of time up front but de-risks the whole fallback strategy; deferring risks discovering the conflict under deadline pressure.
- *My recommendation:* Run the smoke test in the first hour of Story 1.2 — it's cheap and gates a real architectural fallback.

**id: cicd-pipeline**
- *Why it matters:* PRD has no CI/CD section at all; for a hackathon with a hard Sept 10 deadline, some automated lint/build/deploy step reduces last-day surprises.
- *Options:* GitHub Actions (lint + build + deploy to Cloud Run) / manual `gcloud run deploy` only / no CI, ship manually
- *Default:* GitHub Actions with a simple lint → smoke-test → `gcloud run deploy` pipeline.
- *Tradeoffs:* CI adds setup time but catches breakage before demo day; manual-only is faster to start but riskier this close to a fixed deadline.
- *My recommendation:* Minimal GitHub Actions pipeline — just enough to stop a broken deploy from reaching Cloud Run right before the demo.

**id: observability-logging**
- *Why it matters:* PRD requires the agent to "gracefully handle missing data fields" (§6) and never hallucinate numbers, but names no tool for surfacing errors/anomalies in production.
- *Options:* Structured logging only (Python `logging` + Cloud Run's built-in log sink) / add Sentry (Python SDK) for exception tracking
- *Default:* Cloud Run's built-in Cloud Logging, no extra service.
- *Tradeoffs:* Cloud Logging is zero-setup and sufficient for a hackathon demo; Sentry gives better error grouping/alerting but is one more account/integration for a time-boxed sprint.
- *My recommendation:* Cloud Logging only — proportionate to a hackathon timeline; revisit if this becomes a real product post-hackathon.

**id: python-test-framework**
- *Why it matters:* PRD sets hard accuracy requirements (variance math must match manual accounting to the dollar) but specifies no test tooling to enforce that.
- *Options:* pytest (unit tests on the deterministic SQL/variance logic) / no formal tests, manual verification only
- *Default:* pytest, focused narrowly on the variance-calculation and query-guardrail logic.
- *Tradeoffs:* Even a small pytest suite catches regressions in the "never hallucinate dollar amounts" guarantee; skipping tests is faster short-term but riskier given that exact accuracy is a stated non-functional requirement.
- *My recommendation:* A small, targeted pytest suite around ClickHouse query results and variance math — not full coverage, just the numbers that must never be wrong.

---

## 4. Detailed Spec

**Agent Framework**
- Google Cloud ADK, `google-adk==0.27.1`. System prompt frames the agent as "a veteran line producer analyzing today's variance." Agent decides which ClickHouse queries to run dynamically based on the day's anomalies — not a fixed pipeline.

**LLM / Reasoning**
- Gemini Enterprise Agent Platform (formerly Vertex AI, renamed Apr 22 2026). Auth: project+location-based ("Vertex-style"), never an AI-Studio-style bare API key in the final submission path. Model ID confirmed live at implementation time (see follow-up question above).

**Analytics Engine / MCP**
- ClickHouse Cloud, accessed only via its managed MCP server — no direct SQL driver in the agent code. Dynamic schema introspection preferred over hardcoded schema assumptions, so the agent survives schema evolution.
- Operational constraints to build in from day one, not discover live: hourly MCP token refresh; 15-minute ClickHouse idle timeout (don't assume a held-open connection between infrequent invocations); mandatory query guardrails (`max_execution_time`, `max_result_rows`, `max_result_rows_to_read`) on every agent-issued query.

**Data Model (ClickHouse, `MergeTree`)**
- `shooting_schedule` — planned schedule (shoot_day, scene_id, location, int/ext, estimated hours/cost, crew count), ordered by `shoot_day`.
- `daily_actuals` — nightly ingested actuals (actual hours/cost, OT hours, delay reason, weather impact), ordered by `(shoot_day, timestamp)`.
- `production_benchmarks` — seeded historical comparables (avg setup time, avg OT %, weather failure rate), ordered by `scene_type`.

**Data Ingestion**
- Google Cloud Storage + Cloud Functions parse CSV timecards, PDF wrap reports, and JSON slate data into the three tables above.

**Agent HTTP Wrapper / Hosting**
- Lightweight FastAPI or Flask wrapper (see follow-up question) exposes the ADK agent over HTTP, deployed on Cloud Run as the primary target. Agent Engine (`google-cloud-aiplatform[agent_engines,adk]>=1.101.0`) is installed and smoke-tested as a fallback deployment path — cheap to pivot to if judging criteria, deployment complexity, or ADK packaging issues favor it.

**Frontend**
- Streamlit: file upload (CSV/PDF/JSON), report viewer, and chat interface for follow-up queries (stretch goal F5).

**Output & Notifications**
- Structured report (Executive Summary, Critical Alerts, Tomorrow's Risk Forecast, Recommended Actions) generated as PDF/JSON.
- Posted to Slack via Webhook API.
- REST endpoint exposed for call-sheet software to pull revised recommendations.

**Security**
- Google Cloud IAM for access control. No PII in LLM prompts — only anonymized crew IDs and role categories reach the model.

**CMS / Subscriptions / Multi-tenant Auth**
- N/A. No editorial content, no billing, no external user signup system — access is IAM-gated for internal use during the hackathon.

---

## 5. Deployment / Data Flow
*(Replaces the Next.js "Rendering Strategy" section — no SSG/SSR/CSR applies to this architecture.)*

```
User uploads daily files (Streamlit)
    ↓
Cloud Function parses → inserts into ClickHouse
    ↓
Gemini ADK Agent invoked (Cloud Run, FastAPI/Flask wrapper)
    ├── Tool: query_clickhouse(...) via managed MCP — variance metrics
    ├── Tool: query_clickhouse(...) via managed MCP — historical benchmarks
    ├── Tool: query_clickhouse(...) via managed MCP — cumulative burn
    ↓
LLM reasons across results (Gemini Enterprise Agent Platform)
    ↓
Structured report JSON generated
    ↓
Posted to Slack + rendered in Streamlit UI + exposed via REST endpoint
```

---

## 6. Operational Ready Checklist

- [ ] Pin exact `mcp` patch version and record it (currently floating at `1.x`).
- [ ] Run `google-adk` + `google-cloud-aiplatform[agent_engines,adk]` coexistence smoke test with real import/install evidence (Story 1.2 blocker).
- [ ] Confirm current Gemini model ID against live Model Garden docs — do not hardcode from this document.
- [ ] Implement hourly MCP token refresh handling.
- [ ] Implement reconnect logic for ClickHouse's 15-minute idle timeout.
- [ ] Enforce `max_execution_time` / `max_result_rows` / `max_result_rows_to_read` on every agent-issued query.
- [ ] Decide FastAPI vs Flask for the agent HTTP wrapper.
- [ ] Stand up minimal CI (lint + smoke test + Cloud Run deploy) ahead of the Sep 10 deadline.
- [ ] Verify no PII reaches LLM prompts — anonymized crew IDs/roles only, spot-checked.
- [ ] Confirm Google Cloud IAM roles/service accounts are scoped narrowly (not default/broad).

---

## 7. Risks & Mitigations (Top 5, per PRD §10)

| Risk | Mitigation | Owner |
|---|---|---|
| `google-adk==0.27.1` and `google-cloud-aiplatform[agent_engines,adk]` may not coexist cleanly | Explicit smoke test with real install/import evidence before Story 1.2 proceeds — unresolved, don't assume compatibility | Agent/backend developer |
| Agent hallucinates financial figures | All dollar amounts sourced from ClickHouse SQL only; LLM narrates/contextualizes, never computes | Agent/backend developer |
| Hardcoded model ID goes stale before submission | Verify current recommended Gemini model live at implementation time, not from any static doc | Agent/backend developer |
| 3-minute demo too dense | Rehearse timing; focus on one scenario (overtime detection + weather rescheduling) | Product/demo owner |
| Cloud Run deployment choice turns out wrong under real constraints | Agent Engine path kept smoke-tested and alive as a cheap pivot option | Infra/deployment owner |

---

## 8. Permissions Needed

- **Approved:** Replace the template's default Next.js/Supabase/Prisma/Vercel/CMS stack with the PRD's locked Python-based stack (Google ADK, Gemini Enterprise Agent Platform, ClickHouse Cloud + managed MCP, GCS/Cloud Functions, Cloud Run, Streamlit, Slack Webhook) — explicitly authorized by user for this PRD.
- No further elevated scopes or replacements requested.

---

```json
{
  "summary": [
    "Agent framework locked: Google Cloud ADK, google-adk==0.27.1",
    "LLM locked to Gemini Enterprise Agent Platform; exact model ID deferred to implementation",
    "Analytics engine: ClickHouse Cloud via managed MCP server only",
    "No traditional web backend framework — lightweight FastAPI/Flask wrapper on Cloud Run",
    "Frontend: Streamlit (confirmed, not React)",
    "Hosting: Cloud Run primary, Agent Engine smoke-tested fallback",
    "Data ingestion: GCS + Cloud Functions into three ClickHouse tables",
    "No CMS, no billing, no multi-tenant auth — correctly N/A for this hackathon tool",
    "Notifications: Slack Webhook API; output also exposed via REST endpoint",
    "Top unresolved risk: google-adk vs google-cloud-aiplatform coexistence, pending smoke test"
  ],
  "decision_table": [
    {"section": "agent_framework", "status": "Selected", "choice": "google-adk==0.27.1", "reason": "Locked in PRD §7.1"},
    {"section": "llm_reasoning", "status": "Needs Choice", "choice": "Gemini Enterprise Agent Platform (model TBD)", "reason": "PRD defers exact model to implementation time"},
    {"section": "analytics_engine", "status": "Selected", "choice": "ClickHouse Cloud via managed MCP", "reason": "Confirmed available, resolves PRD §12 Q1"},
    {"section": "agent_http_wrapper", "status": "Needs Choice", "choice": "FastAPI or Flask", "reason": "PRD names both, no final pick"},
    {"section": "hosting", "status": "Selected", "choice": "Cloud Run primary, Agent Engine fallback", "reason": "More mature, container-testable, fewer moving parts"},
    {"section": "frontend", "status": "Selected", "choice": "Streamlit", "reason": "Confirmed in v1.1"},
    {"section": "notifications", "status": "Selected", "choice": "Slack Webhook API", "reason": "Report distribution"},
    {"section": "security_privacy", "status": "Selected", "choice": "Google Cloud IAM, no PII in prompts", "reason": "Non-functional requirement"},
    {"section": "dependency_pins", "status": "Needs Choice", "choice": "mcp==1.x patch TBD", "reason": "Not yet confirmed compatible"},
    {"section": "cicd_release", "status": "Needs Choice", "choice": "Not specified", "reason": "No pipeline named in PRD"},
    {"section": "observability", "status": "Needs Choice", "choice": "Not specified", "reason": "No logging/error tool named"},
    {"section": "cms_integration", "status": "N/A", "reason": "No editorial/marketing content"},
    {"section": "subscriptions_billing", "status": "N/A", "reason": "No paid tiers"},
    {"section": "multi_tenant_auth", "status": "N/A", "reason": "IAM-gated internal tool, no app-level user system"}
  ],
  "followup_questions": [
    {"id": "gemini-model-pin", "why_it_matters": "Determines reasoning quality/cost/latency", "options": ["Gemini 3.1 Pro", "Gemini 3.7 Flash", "verify live"], "default": "verify live before Story 1.2", "tradeoffs": ["Pro: stronger reasoning, higher latency/cost", "Flash: faster/cheaper, needs more scaffolding"], "my_recommendation": "Default toward Flash-tier given <30s latency requirement, confirm live"},
    {"id": "agent-http-framework", "why_it_matters": "Determines async support and validation ergonomics", "options": ["FastAPI", "Flask"], "default": "FastAPI", "tradeoffs": ["FastAPI: native async, Pydantic validation", "Flask: simpler, needs extra libs for async"], "my_recommendation": "FastAPI"},
    {"id": "mcp-patch-version", "why_it_matters": "Compatibility with ClickHouse's managed MCP server", "options": ["latest stable 1.x", "docs-recommended pin"], "default": "docs-recommended pin", "tradeoffs": ["latest: max compatibility, risk of drift", "docs pin: conservative, less surprise"], "my_recommendation": "Use ClickHouse-documented version"},
    {"id": "adk-aiplatform-coexistence", "why_it_matters": "Gates whether Agent Engine fallback is viable", "options": ["test early", "defer until needed"], "default": "test early", "tradeoffs": ["early: small time cost, de-risks fallback", "deferred: risk under deadline pressure"], "my_recommendation": "Run smoke test first in Story 1.2"},
    {"id": "cicd-pipeline", "why_it_matters": "Reduces last-day deploy surprises before Sep 10 deadline", "options": ["GitHub Actions", "manual gcloud deploy", "no CI"], "default": "minimal GitHub Actions pipeline", "tradeoffs": ["CI: setup cost, catches breakage", "manual: faster start, riskier near deadline"], "my_recommendation": "Minimal GitHub Actions pipeline"},
    {"id": "observability-logging", "why_it_matters": "Surfacing errors/anomalies without hallucinated data", "options": ["Cloud Logging only", "add Sentry"], "default": "Cloud Logging only", "tradeoffs": ["Cloud Logging: zero setup", "Sentry: better alerting, more integration work"], "my_recommendation": "Cloud Logging only for hackathon scope"},
    {"id": "python-test-framework", "why_it_matters": "Enforces the 'must match manual accounting to the dollar' requirement", "options": ["pytest", "manual verification only"], "default": "pytest", "tradeoffs": ["pytest: catches regressions in variance math", "manual: faster short-term, riskier given accuracy requirement"], "my_recommendation": "Small targeted pytest suite on variance math and query guardrails"}
  ],
  "detailed_spec": {
    "agent_framework": "google-adk==0.27.1, ADK-based, dynamic tool selection",
    "llm": "Gemini Enterprise Agent Platform, project+location auth, model TBD",
    "analytics_engine": "ClickHouse Cloud via managed MCP, dynamic schema introspection",
    "data_ingestion": "GCS + Cloud Functions into shooting_schedule, daily_actuals, production_benchmarks",
    "hosting": "Cloud Run primary, Agent Engine fallback via google-cloud-aiplatform[agent_engines,adk]>=1.101.0",
    "frontend": "Streamlit",
    "notifications": "Slack Webhook API",
    "output": "PDF/JSON report + REST endpoint for call-sheet software",
    "security": "Google Cloud IAM, no PII in prompts"
  },
  "rendering_strategy": [],
  "cms_content_model": [],
  "risks_mitigations": [
    {"risk": "google-adk / google-cloud-aiplatform coexistence unconfirmed", "mitigation": "Real smoke test with install/import evidence before Story 1.2 proceeds", "owner": "Agent/backend developer"},
    {"risk": "Agent hallucinates financial figures", "mitigation": "All dollar amounts from ClickHouse SQL only, LLM never computes", "owner": "Agent/backend developer"},
    {"risk": "Hardcoded model ID goes stale before submission", "mitigation": "Verify current model live at implementation time", "owner": "Agent/backend developer"},
    {"risk": "3-minute demo too dense", "mitigation": "Rehearse timing, focus on one scenario", "owner": "Product/demo owner"},
    {"risk": "Cloud Run deployment choice wrong under real constraints", "mitigation": "Agent Engine kept smoke-tested as cheap pivot", "owner": "Infra/deployment owner"}
  ],
  "permissions_needed": [
    "Approved: replace template's default Next.js/Supabase/Prisma/Vercel/CMS stack with PRD's locked Python/ADK/ClickHouse/Streamlit/Cloud Run stack"
  ]
}
```
