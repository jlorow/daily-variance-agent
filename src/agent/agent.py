import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

# Ensure project root is on Python path for src/ imports
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agent.prompts import PRODUCER_SYSTEM_PROMPT
from src.agent.tools import (
    list_tables,
    get_table_schema,
    execute_query,
    get_variance_for_day,
    get_historical_benchmark,
)

load_dotenv()


def create_agent():
    """Create and return the Daily Variance Agent."""
    tools = [
        list_tables,
        get_table_schema,
        execute_query,
        get_variance_for_day,
        get_historical_benchmark,
    ]

    agent = Agent(
        name="daily_variance_agent",
        model=Gemini(
            model="gemini-2.5-flash",
            client_kwargs={
                "vertexai": True,
                "project": "clickhousetrack",
                "location": "us-central1",
            },
        ),
        instruction=PRODUCER_SYSTEM_PROMPT,
        tools=tools,
    )
    return agent


def create_runner(agent):
    """Create a runner for the agent."""
    session_service = InMemorySessionService()
    runner = Runner(
        agent=agent,
        app_name="daily_variance_agent",
        session_service=session_service,
        auto_create_session=True,
    )
    return runner


if __name__ == "__main__":
    agent = create_agent()
    runner = create_runner(agent)
    print("Agent created successfully with ADC")
    print(f"Agent name: {agent.name}")
    print(f"Model: {agent.model}")
    print(f"Tools registered: {[t.name if hasattr(t, 'name') else t.__name__ for t in agent.tools]}")