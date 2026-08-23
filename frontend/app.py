"""Streamlit frontend for Daily Variance Agent — Dark Analytics Dashboard."""

import asyncio
import os
import re
import sys
import tempfile
import time

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google.genai.types import Content, Part

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

load_dotenv()

from src.agent.agent import create_agent, create_runner
from src.database.tools import get_variance_for_day
from src.ingestion.uploader import get_next_shoot_day, upload_timecard_csv, upload_shooting_schedule_csv

# --- Page Config ---
st.set_page_config(
    page_title="Daily Variance Agent",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Global Dark-Theme CSS ---
st.markdown(
    """
    <style>
    #MainMenu, header, footer {visibility: hidden;}
    .stDeployButton {display: none;}
    .stApp, [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    section[data-testid="stSidebar"] {
        background-color: #0E1117 !important;
    }
    html, body, [class*="css"] {
        color: #E0E0E0 !important;
        font-family: 'Inter', 'Segoe UI', system-ui, sans-serif !important;
    }
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {
        background-color: #161B22 !important;
        padding-top: 1rem !important;
        width: 350px !important;
        min-width: 350px !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] .stMarkdown p {
        color: #8B949E !important;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #161B22 0%, #1C2333 100%);
        border: 1px solid #30363D !important;
        border-radius: 12px !important;
        padding: 1.25rem 1.5rem !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3) !important;
        transition: border-color 0.2s;
    }
    [data-testid="stMetric"]:hover {
        border-color: #00C27C !important;
    }
    [data-testid="stMetricLabel"] {
        color: #8B949E !important;
        font-size: 0.8rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricDelta"] > div {
        font-weight: 600 !important;
    }
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background-color: #00C27C !important;
        color: #0E1117 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.5rem !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.02em !important;
        width: 100% !important;
        transition: background-color 0.2s, transform 0.1s !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #00E08B !important;
        transform: translateY(-1px) !important;
    }
    .stButton > button[kind="primary"]:active {
        transform: translateY(0) !important;
    }
    .streamlit-expanderHeader {
        background-color: #161B22 !important;
        border: 1px solid #30363D !important;
        border-radius: 8px !important;
        color: #C9D1D9 !important;
        font-weight: 600 !important;
    }
    [data-testid="stAlert"] {
        border-radius: 8px !important;
        font-size: 0.9rem !important;
    }
    .section-header {
        color: #FFFFFF;
        font-size: 1.15rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
        padding-bottom: 0.35rem;
        border-bottom: 2px solid #00C27C;
        display: inline-block;
    }
    hr {
        border-color: #30363D !important;
        opacity: 0.4;
    }
    .status-tracker {
        font-family: 'SF Mono', 'Fira Code', monospace;
        font-size: 0.82rem;
        line-height: 1.9;
    }
    .status-tracker .step-done { color: #00C27C; }
    .status-tracker .step-active { color: #FFC107; }
    .status-tracker .step-pending { color: #484F58; }
    .stSelectbox > div > div,
    .stFileUploader > div {
        background-color: #161B22 !important;
        border-color: #30363D !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --- Session State Init (must be before sidebar) ---
if "report" not in st.session_state:
    st.session_state.report = None
if "variance_data" not in st.session_state:
    st.session_state.variance_data = None
if "last_day" not in st.session_state:
    st.session_state.last_day = None
if "agent_trace" not in st.session_state:
    st.session_state.agent_trace = []
if "status_step" not in st.session_state:
    st.session_state.status_step = -1
if "run_agent" not in st.session_state:
    st.session_state.run_agent = False
if "run_day" not in st.session_state:
    st.session_state.run_day = None


# --- Sidebar ---
with st.sidebar:
    st.markdown(
        "<h1 style='font-size:1.15rem; margin-bottom:2px;'>\U0001f3ac The Daily Variance Agent</h1>"
        "<p style='font-size:0.78rem; color:#8B949E; margin-top:0;'>"
        "AI-Powered Production Variance Analysis</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # --- Data Upload ---
    st.markdown(
        "<span class='section-header'>Data Upload</span>",
        unsafe_allow_html=True,
    )

    uploaded_schedule = st.file_uploader(
        "Upload shooting schedule CSV",
        type=["csv"],
        label_visibility="collapsed",
        help="Upload shooting schedule data (planned estimates).",
    )

    if uploaded_schedule is not None:
        temp_path = os.path.join(tempfile.gettempdir(), uploaded_schedule.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_schedule.getvalue())

        with st.spinner("Ingesting schedule into ClickHouse..."):
            result = upload_shooting_schedule_csv(temp_path)

        if result["status"] == "success":
            st.success(
                f"Schedule: **{result['rows_inserted']}** rows inserted"
            )
        else:
            st.error(f"Schedule insert failed: {result.get('error')}")

    uploaded_file = st.file_uploader(
        "Upload timecard CSV",
        type=["csv"],
        label_visibility="collapsed",
        help="Upload daily timecard data to ingest into ClickHouse.",
    )

    if uploaded_file is not None:
        temp_path = os.path.join(tempfile.gettempdir(), uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getvalue())

        with st.spinner("Ingesting into ClickHouse..."):
            result = upload_timecard_csv(temp_path)

        if result["status"] == "success":
            st.success(
                f"Inserted **{result['rows_inserted']}** rows for day(s) {result['shoot_days']}"
            )
        else:
            st.error(f"Insert failed: {result.get('error')}")

    st.markdown("---")

    # --- Analysis Setup ---
    st.markdown(
        "<span class='section-header'>Analysis Setup</span>",
        unsafe_allow_html=True,
    )
    next_day = get_next_shoot_day()
    day_options = list(range(1, next_day))
    selected_day = st.selectbox(
        "Shoot Day",
        day_options,
        index=len(day_options) - 1,
        label_visibility="collapsed",
    )

    generate_clicked = st.button(
        "Generate Variance Report",
        type="primary",
        use_container_width=True,
    )

    st.markdown("---")

    # --- Execution Status ---
    st.markdown(
        "<span class='section-header'>Execution Status</span>",
        unsafe_allow_html=True,
    )

    # Render status from session state (survives reruns)
    step = st.session_state.status_step
    steps = ["Ingestion", "Variance Calc", "Reasoning", "Report Gen"]
    lines = []
    for i, label in enumerate(steps):
        if i < step:
            icon, cls = "DONE", "step-done"
        elif i == step:
            icon, cls = "RUNNING", "step-active"
        else:
            icon, cls = "PENDING", "step-pending"
        lines.append(f'<span class="{cls}">[{icon}] {label}</span>')
    status_html = (
        '<div class="status-tracker">' + " &rarr; ".join(lines) + "</div>"
    )
    st.markdown(status_html, unsafe_allow_html=True)


# --- Trigger agent run via session_state (avoids sidebar scope issues) ---
if generate_clicked:
    st.session_state.run_agent = True
    st.session_state.run_day = selected_day
    st.session_state.status_step = 0
    st.rerun()

# --- Agent execution (runs outside sidebar scope) ---
if st.session_state.run_agent:
    day_to_run = st.session_state.run_day

    # Step 1: Variance Calc
    st.session_state.status_step = 1
    variance_raw = get_variance_for_day(day_to_run)
    st.session_state.variance_data = variance_raw

    # Step 2: Reasoning
    st.session_state.status_step = 2

    async def _run_agent():
        agent = create_agent()
        runner = create_runner(agent)
        prompt = (
            f"Analyze the production variance for shoot day {day_to_run}. "
            "What went wrong, what did it cost, and what should we do tomorrow?"
        )
        trace_log = []
        response_text = ""

        async for event in runner.run_async(
            user_id="streamlit_user",
            session_id=f"day_{day_to_run}",
            new_message=Content(role="user", parts=[Part(text=prompt)]),
        ):
            timestamp = time.strftime("%H:%M:%S")

            # ADK 2.7.1: tool calls, tool results, and text are all in event.content.parts
            if hasattr(event, 'content') and event.content and hasattr(event.content, 'parts') and event.content.parts:
                for part in event.content.parts:
                    # Tool call: model decides to call a function
                    if hasattr(part, 'function_call') and part.function_call:
                        fc = part.function_call
                        trace_log.append({
                            "timestamp": timestamp,
                            "type": "tool_call",
                            "tool": fc.name if hasattr(fc, 'name') else 'unknown',
                            "args": dict(fc.args) if hasattr(fc, 'args') and fc.args else {},
                        })
                    # Tool result: function returns data to the model
                    elif hasattr(part, 'function_response') and part.function_response:
                        fr = part.function_response
                        result = fr.response if hasattr(fr, 'response') else None
                        if isinstance(result, dict) and 'rows' in result:
                            preview = f"{len(result.get('rows', []))} rows"
                        else:
                            preview = str(result)[:200] if result is not None else "None"
                        trace_log.append({
                            "timestamp": timestamp,
                            "type": "tool_result",
                            "tool": fr.name if hasattr(fr, 'name') else 'unknown',
                            "result_preview": preview,
                        })
                    # Model text response: the final report narrative
                    elif hasattr(part, 'text') and part.text:
                        response_text = part.text
                        trace_log.append({
                            "timestamp": timestamp,
                            "type": "model_response",
                            "text_preview": part.text[:300],
                        })

        return response_text, trace_log

    with st.spinner("Agent is analyzing..."):
        report, trace = asyncio.run(_run_agent())

    # Step 3: Done
    st.session_state.status_step = 3
    st.session_state.report = report
    st.session_state.agent_trace = trace
    st.session_state.last_day = day_to_run
    st.session_state.run_agent = False
    st.session_state.run_day = None
    st.rerun()


# --- Dashboard View ---
fallback_day = st.session_state.last_day or 1
active_day = fallback_day
st.markdown(
    f"### Overview: Daily Summary - Day {active_day}"
    + ("" if st.session_state.report is None else " - High Variance Detected"),
    unsafe_allow_html=True,
)
st.markdown("")

# --- Row 1: KPI Cards ---
variance_raw = st.session_state.variance_data
if variance_raw and "rows" in variance_raw and variance_raw["rows"]:
    cols_idx = variance_raw["columns"]
    df = pd.DataFrame(variance_raw["rows"], columns=cols_idx)

    total_actual_cost = df["actual_cost"].sum() if "actual_cost" in df.columns else 0
    total_estimated_cost = (
        df["estimated_cost"].sum() if "estimated_cost" in df.columns else 0
    )
    budget_variance = total_actual_cost - total_estimated_cost
    budget_var_pct = (
        (budget_variance / total_estimated_cost * 100) if total_estimated_cost else 0
    )

    total_actual_hrs = df["actual_hours"].sum() if "actual_hours" in df.columns else 0
    total_estimated_hrs = (
        df["estimated_hours"].sum() if "estimated_hours" in df.columns else 0
    )
    schedule_variance = total_actual_hrs - total_estimated_hrs
    schedule_var_pct = (
        (schedule_variance / total_estimated_hrs * 100) if total_estimated_hrs else 0
    )

    kpi1, kpi2, kpi3 = st.columns(3)

    with kpi1:
        st.metric(
            "Total Actual Cost",
            f"${total_actual_cost:,.0f}",
            delta=f"${budget_variance:+,.0f} vs est.",
            delta_color="inverse",
        )
    with kpi2:
        st.metric(
            "Budget Variance",
            f"${budget_variance:+,.0f}",
            delta=f"{budget_var_pct:+.1f}%",
            delta_color="inverse",
        )
    with kpi3:
        st.metric(
            "Schedule Variance",
            f"{schedule_variance:+.1f} hrs",
            delta=f"{schedule_var_pct:+.1f}%",
            delta_color="inverse",
        )

    st.markdown("")

    # --- Row 2: Chart + Recommendations ---
    col_chart, col_action = st.columns([2, 1])

    with col_chart:
        st.markdown(
            "<span class='section-header'>Variance Distribution by Dept</span>",
            unsafe_allow_html=True,
        )

        if "location" in df.columns and "variance_hours" in df.columns:
            import altair as alt

            chart_df = (
                df.groupby("location", as_index=False)["variance_hours"]
                .sum()
                .sort_values("variance_hours", ascending=False)
            )

            chart = (
                alt.Chart(chart_df)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X(
                        "variance_hours:Q",
                        title="Variance (Hours)",
                        axis=alt.Axis(
                            grid=False,
                            labelColor="#8B949E",
                            titleColor="#8B949E",
                        ),
                    ),
                    y=alt.Y(
                        "location:N",
                        title=None,
                        sort="-x",
                        axis=alt.Axis(labelColor="#C9D1D9", domainColor="#30363D"),
                    ),
                    color=alt.Color(
                        "variance_hours:Q",
                        scale=alt.Scale(
                            domain=[
                                chart_df["variance_hours"].min(),
                                0,
                                chart_df["variance_hours"].max(),
                            ],
                            range=["#00C27C", "#30363D", "#F85149"],
                        ),
                        legend=None,
                    ),
                    tooltip=[
                        alt.Tooltip("location:N", title="Location"),
                        alt.Tooltip(
                            "variance_hours:Q",
                            title="Variance Hrs",
                            format="+.1f",
                        ),
                    ],
                )
                .properties(
                    height=max(200, len(chart_df) * 32),
                    background="transparent",
                )
                .configure_view(stroke=None)
            )
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("No location-level variance data available.")

    with col_action:
        st.markdown(
            "<span class='section-header'>Recommended Action</span>",
            unsafe_allow_html=True,
        )
        if st.session_state.report:
            report_text = st.session_state.report
            rec_match = re.search(
                r"RECOMMENDED ACTION[:\s]*(.*?)(?=\n\n|\Z)",
                report_text,
                re.IGNORECASE | re.DOTALL,
            )
            if rec_match:
                action_text = rec_match.group(1).strip()
                st.error(f"**{action_text}**")
            else:
                paragraphs = [p.strip() for p in report_text.split("\n\n") if p.strip()]
                if paragraphs:
                    st.error(f"**{paragraphs[-1]}**")
        else:
            st.info("Generate a report to see recommended actions.")

    st.markdown("")

    # --- Row 3: Raw Data + Risk Forecast ---
    col_data, col_risk = st.columns([2, 1])

    with col_data:
        with st.expander("Data Inspector - Raw Variance Data", expanded=False):
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
            )

    with col_risk:
        st.markdown(
            "<span class='section-header'>Tomorrow's Risk Forecast</span>",
            unsafe_allow_html=True,
        )
        if st.session_state.report:
            report_text = st.session_state.report
            risk_match = re.search(
                r"TOMORROW'?S RISK[:\s]*(.*?)(?=\n\n|\Z)",
                report_text,
                re.IGNORECASE | re.DOTALL,
            )
            if risk_match:
                risk_text = risk_match.group(1).strip()
                st.warning(risk_text)
            else:
                st.info("Risk forecast not available in this report.")
        else:
            st.info("Generate a report to see the risk forecast.")

    # --- Export Report ---
    if st.session_state.report:
        import json
        from datetime import datetime

        st.markdown("")
        export_data = {
            "generated_at": datetime.now().isoformat(),
            "shoot_day": st.session_state.last_day,
            "report": st.session_state.report,
            "agent_trace": st.session_state.agent_trace,
        }
        json_str = json.dumps(export_data, indent=2, default=str)
        st.download_button(
            label="\U0001f4e5 Download Report as JSON",
            data=json_str,
            file_name=f"daily_variance_report_day_{st.session_state.last_day}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
        )

    # --- Agent Trace ---
    if st.session_state.agent_trace:
        st.markdown("")
        with st.expander("View Agent Trace - How was this report built?", expanded=False):
            st.markdown("**This shows the agent's step-by-step reasoning:**")
            for step in st.session_state.agent_trace:
                ts = step.get("timestamp", "")
                step_type = step.get("type", "unknown")

                if step_type == "tool_call":
                    tool_name = step.get("tool", "unknown")
                    args = step.get("args", {})
                    st.markdown(
                        f"`{ts}` **Tool Call:** `{tool_name}`"
                    )
                    st.json(args)

                elif step_type == "tool_result":
                    tool_name = step.get("tool", "unknown")
                    preview = step.get("result_preview", "")
                    st.markdown(
                        f"`{ts}` **Tool Result:** `{tool_name}` -> {preview}"
                    )

                elif step_type == "model_response":
                    preview = step.get("text_preview", "")
                    st.markdown(
                        f"`{ts}` **Model:** {preview}..."
                    )

                else:
                    st.markdown(
                        f"`{ts}` **Info:** {str(step)[:200]}"
                    )

else:
    # ======================== EMPTY STATE ========================
    st.markdown("")

    # ---- Hero icon + welcome (pure markdown) ----
    st.markdown("# :clapper: Welcome to the Daily Variance Agent")
    st.caption("Your AI-powered assistant for catching production overruns before they happen.")
    st.markdown("")

    # ---- How it works (pure Streamlit markdown, no HTML) ----
    st.info(
        "**How It Works**\n\n"
        "**1. Upload** - Drop your daily timecards (CSV) in the sidebar.\n\n"
        "**2. Select** - Choose the shoot day you want to analyze.\n\n"
        "**3. Generate** - Click **Generate Variance Report** to query ClickHouse and receive AI recommendations.\n\n"
        "*<- Start in the sidebar ->*"
    )

    # ---- Skeleton wireframe (native st.metric + st.columns) ----
    st.markdown("#### :bar_chart: Dashboard Preview")
    _sk1, _sk2, _sk3 = st.columns(3)
    _sk1.metric("Total Actual Cost", "$0")
    _sk2.metric("Budget Variance", "$0")
    _sk3.metric("Schedule Variance", "0.0 hrs")

    _sk4, _sk5 = st.columns([2, 1])
    with _sk4:
        with st.expander("Variance by Dept", expanded=False):
            st.caption("Chart will appear here once data is loaded.")
    with _sk5:
        with st.expander("Recommended Action", expanded=False):
            st.caption("AI recommendations will appear here.")

    st.markdown("")
    st.caption("Powered by ClickHouse + Gemini")
    # ====================== END EMPTY STATE ======================

# --- Footer ---
st.markdown("---")
st.caption("Built with Google ADK + ClickHouse - Agentic Cinema Hackathon")
