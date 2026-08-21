# Product Requirements Document: The Daily Variance Agent
**Hackathon:** Agentic Cinema — Google Cloud x ClickHouse Track
**Version:** 1.1
**Date:** August 21, 2026
**Status:** Approved for Development Sprint — Story 1.1 audit in progress

---

## Revision Log (v1.0 → v1.1)

Tracked explicitly rather than silently overwritten, per project process discipline — anything below was a real decision or correction made after v1.0's draft, with the reason it changed.

| Section | v1.0 said | v1.1 says | Why it changed |
|---|---|---|---|
| §3, §7.1 | Gemini 2.5 Pro (Enterprise) | Current-generation Gemini Flash/Pro model — **exact model ID to be verified at implementation time**, not hardcoded from this document | Live verification (Aug 2026) found Gemini 2.5 Flash/Pro already carry a retirement date (Oct 16, 2026) and are no longer Google's current recommendation. Gemini 3.5/3.6/3.7 Flash and Gemini 3.1 Pro have shipped since the original draft, with 3.7 Flash (Aug 13, 2026) explicitly positioned for coding/agentic use cases. This model space is moving fast (three releases in the month before this revision) — don't hardcode a model ID from any static document, confirm live at the point of implementation. |
| §3, §7.1 | "Gemini Enterprise" / "Vertex AI" used loosely | **Gemini Enterprise Agent Platform** (formerly Vertex AI, renamed April 22, 2026) | Google's own rename — Vertex AI is now Gemini Enterprise Agent Platform. Auth pattern is project+location based ("Vertex-style"), not an AI-Studio-style bare API key. AI Studio remains prototyping-only; the final submission must use Enterprise-style project/location auth. |
| §7.1 | Hosting: Agent Engine | **Primary: Cloud Run**, serving the ADK agent through a lightweight FastAPI/Flask HTTP wrapper. Agent Engine remains smoke-tested as a fallback. | Decision made under acknowledged uncertainty: Cloud Run is more mature, container-testable locally, and has fewer moving parts for a time-constrained hackathon. `google-cloud-aiplatform[agent_engines,adk]` is still installed and smoke-tested in Story 1.2 so pivoting to Agent Engine later stays cheap if real constraints favor it. **Revisit if judging criteria, deployment complexity, or ADK packaging issues point the other way.** |
| §7.1 | Frontend: Minimal Streamlit or React dashboard | **Streamlit**, confirmed | Open decision resolved — no longer an either/or. |
| §7.1, §7.4 | Dependency versions unspecified | Pinned: `google-adk==0.27.1`, `mcp==1.x` (exact patch version to be determined and recorded in Story 1.2), `google-cloud-aiplatform[agent_engines,adk]>=1.101.0` | Concrete pins established during environment planning. Whether the two Google packages coexist cleanly is **not yet confirmed** — Story 1.2 requires real evidence (actual import/smoke-test output) before this is treated as settled. |
| §7.4 | MCP integration described at a high level only | Added known operational constraints: hourly MCP token refresh, 15-minute ClickHouse idle timeout, query guardrails (`max_execution_time`, `max_result_rows`, `max_result_rows_to_read`), dynamic schema introspection preferred over hardcoded schema assumptions | These are real, specific operational behaviors of ClickHouse's managed MCP server discovered during planning — not present in v1.0 because they weren't known yet. |
| §12, Q1 | Open: does ClickHouse Cloud offer a managed MCP server? | **Resolved: yes.** See §7.4 for the specific operational behaviors now known about it. | Directly answered by the operational-gotcha findings above — if these specifics are known, the managed server exists and has been evaluated. |
| §11 | 33-day sprint plan, table structure only, no dates filled in | Deadline confirmed authoritative: **September 10, 2026, 12:00 AM GMT+3** (resolves an earlier internal discrepancy against a different date). Sprint plan dates still need to be filled in against this confirmed deadline — table structure unchanged pending that pass. | Deadline had two conflicting dates circulating; the live Devpost page is the authoritative source and was checked directly. |
| New | — | Development workflow (who implements, how work is verified, branch/story discipline) is intentionally **not** described in this document. | A PRD describes product requirements, not process. Implementation workflow lives in the project's separate handoff/process document, kept deliberately out of this file so the two don't drift into each other. |

Everything not listed in this table is unchanged from v1.0 and still reflects the current plan.

---

## 1. Elevator Pitch

Film productions hemorrhage money when overruns are discovered too late. Every evening, line producers spend hours manually reconciling shooting reports, timecards, and schedule slippage in spreadsheets—only to find out yesterday that they were already over budget three days ago.

**The Daily Variance Agent** is a single Gemini ADK agent that ingests the day's raw production data, queries it against historical and planned data in ClickHouse in real time, and delivers a natural-language producer's report with specific variance alerts and actionable recommendations—before the crew clocks out.

Instead of seven disconnected tools promising to "automate" filmmaking, we give the person holding the budget one precise instrument to answer the only question that matters at wrap: *"How fucked are we, and what do we do about it tomorrow?"*

---

## 2. Problem Statement

### 2.1 The Pain Point
Film and television production operates on a "daily variance" model. Each shooting day generates hundreds of data points: scenes completed vs. scheduled, overtime hours, equipment delays, weather impact, location fees, and talent penalties.

Currently, this data is:
- **Siloed** across PDF timecards, Excel call sheets, accounting software, and crew WhatsApp threads
- **Reconciled manually** by assistant directors and line producers in the 2-hour "wrap window" after shooting ends
- **Analyzed retrospectively**, meaning budget overruns and schedule slippage are identified days or weeks after they become irreversible

A single day of undetected overtime on a $50M production can cost $150,000–$300,000.

### 2.2 Why Existing Tools Fail
- **Scheduling tools (Movie Magic, SetHero)** track the plan, not the variance against the plan.
- **Accounting tools (EP, PSL)** report actuals, but with a 24–72 hour lag.
- **Generic AI chatbots** can summarize documents but cannot perform multi-step analytical reasoning across structured time-series data and recommend specific operational adjustments.

---

## 3. Solution Overview

A stateful, single-purpose agent built on **Gemini Enterprise Agent Platform** (formerly Vertex AI) using the **Google Cloud Agent Development Kit (ADK)**, with **ClickHouse** as the analytical engine via its managed MCP server.

> **Model note:** the specific Gemini model powering reasoning and report generation should be confirmed against Google's current Model Garden / documentation at implementation time, not assumed from this document. As of this revision, Gemini 3.1 Pro is Google's most advanced current reasoning model; Gemini 2.5 Pro (the original v1.0 choice) is legacy and scheduled for retirement on October 16, 2026 — still technically usable before the hackathon deadline, but not the currently recommended choice for a submission meant to demonstrate current capability.

Auth for the submitted agent uses Gemini Enterprise Agent Platform's project+location-based auth pattern. AI Studio-style bare API keys are prototyping-only and must not appear in the final submission's agent path.

The agent performs one workflow, end-to-end:

| Step | Action | Output |
|------|--------|--------|
| **Ingest** | Accepts raw daily production files (CSV timecards, PDF wrap reports, JSON slate data) via upload or API | Structured rows in ClickHouse |
| **Analyze** | Queries ClickHouse to compare actuals vs. planned schedule, budget, and historical benchmarks from prior productions | Variance metrics (hours, dollars, risk scores) |
| **Reason** | Gemini ADK reasons across the analytical results, production context, and constraints | Natural-language insights with confidence levels |
| **Recommend** | Generates specific, actionable next steps | Producer's report + suggested schedule/cost adjustments |
| **Notify** | Pushes report to Slack/email and writes revised call-sheet suggestions to a draft endpoint | Human receives decision-ready briefing |

---

## 4. Target Users

| Persona | Role | Pain | How We Help |
|---------|------|------|-------------|
| **The Line Producer** | Owns the budget | Finds out about overruns too late | Real-time variance alerts with dollar impact |
| **The Unit Production Manager (UPM)** | Runs the physical production | Spends 2+ hours nightly on wrap reports | Receives a structured briefing in 60 seconds |
| **The 1st Assistant Director** | Manages the shooting schedule | Reschedules reactively without data | Gets data-driven recommendations for next-day adjustments |

---

## 5. Functional Requirements

### 5.1 Core Features (MVP — Must Build for Hackathon)

**F1. Daily Data Ingestion**
- Accept CSV/JSON timecard exports (crew ID, role, call time, wrap time, meal penalties)
- Accept PDF wrap reports (scenes shot, pages completed, setups, delays)
- Parse and normalize into ClickHouse tables: `daily_actuals`, `crew_time`, `scene_status`

**F2. Real-Time Variance Querying (ClickHouse)**
- Query planned vs. actual: `SELECT * FROM daily_actuals JOIN shooting_schedule ON ...`
- Calculate cumulative budget burn: `SUM(daily_cost) OVER (ORDER BY shoot_day)`
- Compare against historical production benchmarks stored in ClickHouse
- Identify anomalies (e.g., "Lighting department OT is 340% of historical average for this type of scene")

**F3. Agentic Reasoning & Report Generation**
- Gemini ADK agent with system prompt defining the role: "You are a veteran line producer analyzing today's variance."
- Agent decides which ClickHouse queries to run based on the day's anomalies (not a fixed pipeline)
- Generates structured report sections:
  - **Executive Summary:** "Day 12 of 45. $14,200 over planned burn. On track for 3.2% total overrun if uncorrected."
  - **Critical Alerts:** "Scene 23 ran 4.5 hours over. Cause: equipment delay (lighting package). Impact: $8,400 OT + location extension fee."
  - **Tomorrow's Risk Forecast:** "Weather forecast shows 80% rain. Outdoor scenes 24–26 have a 72% historical failure rate in rain. Recommend splitting coverage or moving to Stage B."
  - **Recommended Actions:** Specific, prioritized list with owner assignments

**F4. Output & Integration**
- Generate PDF/JSON producer's report
- Post summary to Slack webhook
- Expose REST endpoint for call-sheet software to pull revised recommendations

### 5.2 Stretch Goals (If Time Permits)

**F5. Voice/Chat Interface**
- Allow the UPM to ask follow-up questions: *"What if we push Scene 26 to Friday?"* → Agent re-queries ClickHouse and returns revised impact.

**F6. Historical Benchmarking**
- Seed ClickHouse with synthetic historical data from 3–5 mock productions to demonstrate comparative analytics.

---

## 6. Non-Functional Requirements

| Requirement | Specification |
|-------------|---------------|
| **Latency** | Full report generation < 30 seconds after data ingestion |
| **Accuracy** | Variance calculations must match manual accounting to the dollar (deterministic SQL, not LLM math) |
| **Reliability** | Agent must gracefully handle missing data fields (e.g., incomplete timecards) by flagging gaps rather than hallucinating |
| **Security** | Production data is sensitive. Use Google Cloud IAM for access control. No PII in LLM prompts—only anonymized crew IDs and role categories |
| **Scalability** | ClickHouse schema designed to handle 10,000+ rows/day per production |

---

## 7. Technical Architecture

### 7.1 Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Agent Framework** | Google Cloud ADK (Agent Development Kit), pinned `google-adk==0.27.1` | Stateful agent reasoning, tool orchestration, state tracking |
| **LLM** | Gemini Enterprise Agent Platform — **confirm current model ID at implementation time** (see §3 note) | Natural language reasoning, report generation, query planning |
| **Analytics Engine** | ClickHouse Cloud (via managed MCP server) | Real-time OLAP queries on production time-series data |
| **Data Ingestion** | Google Cloud Storage + Cloud Functions | File upload, parsing, ETL into ClickHouse |
| **Hosting** | **Cloud Run (primary)** — ADK agent served via a lightweight FastAPI/Flask wrapper. Agent Engine smoke-tested via `google-cloud-aiplatform[agent_engines,adk]>=1.101.0` as a documented fallback path. | Serverless deployment of ADK agent |
| **Frontend** | Streamlit | File upload, report viewer, chat interface |
| **Notifications** | Slack Webhook API | Report distribution |

### 7.2 Data Model (ClickHouse)

```sql
-- Planned shooting schedule
CREATE TABLE shooting_schedule (
    shoot_day UInt16,
    scene_id String,
    location String,
    int_ext Enum('INT', 'EXT'),
    estimated_hours Float32,
    estimated_cost Float32,
    crew_count UInt16
) ENGINE = MergeTree()
ORDER BY shoot_day;

-- Daily actuals (ingested each evening)
CREATE TABLE daily_actuals (
    shoot_day UInt16,
    scene_id String,
    actual_hours Float32,
    actual_cost Float32,
    crew_overtime_hours Float32,
    delay_reason Nullable(String),
    weather_impact Bool,
    timestamp DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (shoot_day, timestamp);

-- Historical benchmarks (seeded data)
CREATE TABLE production_benchmarks (
    scene_type String,
    avg_setup_time Float32,
    avg_overtime_pct Float32,
    weather_failure_rate Float32
) ENGINE = MergeTree()
ORDER BY scene_type;
```

### 7.3 Agent Workflow (ADK)

```
[User uploads daily files]
    ↓
[Cloud Function parses → inserts into ClickHouse]
    ↓
[Gemini ADK Agent invoked]
    ├── Tool: query_clickhouse("SELECT variance_metrics FROM daily_actuals...")
    ├── Tool: query_clickhouse("SELECT historical_avg FROM production_benchmarks...")
    ├── Tool: query_clickhouse("SELECT cumulative_burn FROM daily_actuals...")
    ↓
[LLM reasons across results]
    ↓
[Generate structured report JSON]
    ↓
[Post to Slack + Render in UI]
```

### 7.4 MCP Integration

- Use the **ClickHouse managed MCP server** to expose SQL query tools to the ADK agent — confirmed available (resolves §12, Q1 below).
- The agent dynamically constructs queries based on the day's context rather than using hardcoded SQL. **Dynamic schema introspection is preferred** over assuming a fixed schema, so the agent stays correct if tables evolve.
- All database interactions route through MCP for secure, governed access.
- **Known operational constraints, confirmed during planning — build around these explicitly, don't discover them live:**
  - **Hourly MCP token refresh** — the agent's MCP session token must be refreshed on an hourly cadence; a long-running session will fail auth silently if this isn't handled.
  - **15-minute ClickHouse idle timeout** — a connection idle for 15 minutes will be dropped; don't assume a held-open connection stays valid between infrequent agent invocations.
  - **Query guardrails required:** `max_execution_time`, `max_result_rows`, `max_result_rows_to_read` must be set on agent-issued queries to prevent a runaway or malformed query from consuming excessive ClickHouse resources.

---

## 8. Demo Script (3-Minute Video Outline)

**Scene 1: The Problem (30 sec)**
- Show a chaotic film set. Cut to a line producer at 11 PM, scrolling through spreadsheets, rubbing their eyes.
- Text overlay: "By the time production knows it's over budget, it's already too late."

**Scene 2: The Upload (30 sec)**
- User drags today's timecard CSV and wrap report PDF into the web UI.
- ClickHouse ingestion animation. "Data normalized in 3 seconds."

**Scene 3: The Agent at Work (60 sec)**
- Show the ADK agent reasoning in real-time (logs or visual trace).
- ClickHouse queries executing: variance calculations, historical comparisons.
- Gemini generates the report. Highlight specific insights:
  - "Scene 23: 4.5h over. $8,400 impact."
  - "Rain forecast tomorrow: 72% historical failure rate for EXT scenes."
  - "Recommendation: Split coverage to Stage B. Saves $12,300."

**Scene 4: The Decision (30 sec)**
- Producer reads the Slack notification on their phone.
- Text overlay: "From wrap to decision in 90 seconds."
- Producer approves the recommendation. Next day's call sheet auto-updates.

**Scene 5: Architecture & Partner Integration (30 sec)**
- Diagram: Google Cloud ADK → ClickHouse MCP → Real-time analytics.
- "Built with Gemini Enterprise Agent Platform and ClickHouse."

---

## 9. Success Metrics (Hackathon Judging Alignment)

| Criteria | How We Address It |
|----------|-------------------|
| **Technological Implementation** | Native ADK agent with dynamic ClickHouse MCP tool calling. Deterministic SQL for calculations; LLM only for reasoning and synthesis. |
| **Design** | Single coherent product with clear input (raw files) → output (producer's report). No feature sprawl. |
| **Potential Impact** | Solves a daily, high-stakes problem for a specific persona. Quantifiable cost savings ($8K–$300K per detected overrun). |
| **Quality of Idea** | Non-obvious: targets *variance detection* rather than generic scheduling. Acknowledges human decision-making ("recommends" vs. "automates"). |

---

## 10. Risks & Mitigations

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| **ClickHouse MCP server unavailable or unstable** | Low (resolved — server confirmed available; see §7.4 for known constraints to build around) | Query guardrails and idle-timeout/token-refresh handling built in from the start, not bolted on later. |
| **Synthetic data looks unconvincing** | Medium | Use realistic film production data schemas based on industry-standard wrap reports and timecards |
| **3-minute demo too dense** | High | Rehearse timing ruthlessly. Focus on ONE scenario: overtime detection + weather-based rescheduling recommendation |
| **Agent hallucinates financial figures** | High | All dollar amounts come from ClickHouse SQL queries, never LLM arithmetic. LLM only narrates and contextualizes |
| **`google-adk==0.27.1` and `google-cloud-aiplatform[agent_engines,adk]` don't coexist cleanly** | Unresolved | Explicit smoke test required in Story 1.2 with real install/import evidence before this is trusted, not assumed compatible |
| **Hardcoded model ID goes stale before submission** | Medium | Verify the current recommended Gemini model directly against live docs/Model Garden at implementation time — do not copy a model name from this or any static planning document without re-checking |
| **Cloud Run deployment choice turns out wrong under real constraints** | Low–Medium (deliberately hedged) | Agent Engine path kept alive via the smoke-tested dependency so pivoting stays cheap if judging criteria or packaging issues favor it |

---

## 11. Development Sprint Plan

**Deadline (confirmed authoritative): September 10, 2026, 12:00 AM GMT+3.**

The detailed week-by-week/story-by-story plan is tracked in the project's separate stories/tasks document, not duplicated here — see that document for the atomic breakdown of environment bootstrap and subsequent feature work. This section should be filled in with actual sprint dates reconciled against the confirmed deadline above once that breakdown is finalized.

| Week | Focus | Deliverable |
|------|-------|-------------|
| *(to be filled in — reconcile against Sep 10, 2026 deadline and the separate stories document)* | | |

---

## 12. Open Questions

1. ~~Does ClickHouse Cloud offer a managed MCP server, or do we need to self-host the MCP adapter?~~ **Resolved: yes**, a managed MCP server is available and confirmed. See §7.4 for its known operational behavior (token refresh cadence, idle timeout, required query guardrails).
2. Should we target a specific production type (e.g., episodic TV with repeating schedules vs. feature films) for more compelling benchmarking? *(Still open.)*
3. Can we secure a testimonial or validation quote from an industry professional to strengthen the impact narrative? *(Still open.)*

---

**Prepared for:** Agentic Cinema Hackathon — ClickHouse Track
**Built with:** Google Cloud ADK, Gemini Enterprise Agent Platform, ClickHouse Cloud, Cloud Run
