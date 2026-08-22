"""Streamlit frontend for Daily Variance Agent."""

import asyncio
import os
import sys
import tempfile

import streamlit as st
from dotenv import load_dotenv
from google.genai.types import Content, Part

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

load_dotenv()

from src.agent.agent import create_agent, create_runner
from src.database.tools import get_variance_for_day
from src.ingestion.uploader import get_next_shoot_day, upload_timecard_csv

st.set_page_config(page_title="Daily Variance Agent", layout="wide")

st.title("🎬 Daily Variance Agent")
st.subheader("AI-powered production variance analysis")

# Sidebar: Upload
st.sidebar.header("Upload Daily Data")
uploaded_file = st.sidebar.file_uploader("Upload timecard CSV", type=["csv"])

if uploaded_file is not None:
    # Save to temp file
    temp_path = os.path.join(tempfile.gettempdir(), uploaded_file.name)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getvalue())

    # Insert into ClickHouse
    with st.spinner("Inserting data into ClickHouse..."):
        result = upload_timecard_csv(temp_path)

    if result["status"] == "success":
        st.sidebar.success(
            f"Inserted {result['rows_inserted']} rows for day(s) {result['shoot_days']}"
        )
    else:
        st.sidebar.error(f"Insert failed: {result.get('error')}")

# Main: Analysis
st.header("Analyze Production Day")

# Day selector
next_day = get_next_shoot_day()
day_options = list(range(1, next_day))
selected_day = st.selectbox(
    "Select shoot day to analyze", day_options, index=len(day_options) - 1
)

if st.button("🔍 Generate Variance Report", type="primary"):
    with st.spinner("Agent is analyzing..."):

        async def run_agent():
            agent = create_agent()
            runner = create_runner(agent)

            prompt = (
                f"Analyze the production variance for shoot day {selected_day}. "
                "What went wrong, what did it cost, and what should we do tomorrow?"
            )

            # run_async() returns an async generator of events
            # We iterate and collect the final model response
            response_text = ""
            async for event in runner.run_async(
                user_id="streamlit_user",
                session_id=f"day_{selected_day}",
                new_message=Content(role="user", parts=[Part(text=prompt)]),
            ):
                # ADK events: check for final model response
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts') and event.content.parts:
                        # Gemini response parts
                        for part in event.content.parts:
                            if hasattr(part, 'text') and part.text:
                                response_text = part.text
                    elif hasattr(event.content, 'text'):
                        response_text = event.content.text

            return response_text

        # Bridge async to sync
        report = asyncio.run(run_agent())

    # Display report
    st.success("Report generated!")
    st.markdown("---")
    st.markdown(report)

    # Optional: Show raw data
    with st.expander("View raw variance data"):
        raw = get_variance_for_day(selected_day)
        st.json(raw)

# Footer
st.markdown("---")
st.caption("Built with Google ADK + ClickHouse for Agentic Cinema Hackathon")