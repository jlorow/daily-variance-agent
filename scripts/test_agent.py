import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Ensure project root is on Python path for src/ imports
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from google.genai import types as genai_types

load_dotenv()

from src.agent.agent import create_agent, create_runner


async def run_single_prompt(runner, user_id, session_id, prompt_text):
    """Send a single prompt to the agent and collect the final text response."""
    content = genai_types.Content(
        role="user",
        parts=[genai_types.Part(text=prompt_text)],
    )

    events = []
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        events.append(event)
        # Print tool call / response events so we can see what the agent is doing
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.function_call:
                    print(f"  [TOOL CALL] {part.function_call.name}({part.function_call.args})")
                elif part.function_response:
                    print(f"  [TOOL RESPONSE] {part.function_response.name}")

    # Find the final response event
    final_events = [e for e in events if e.is_final_response()]
    if not final_events:
        return "(No final response received)"

    final = final_events[-1]
    if final.content and final.content.parts:
        return "".join(p.text or "" for p in final.content.parts)
    return "(Empty final response)"


async def main():
    print("=" * 60)
    print("Story 3: ADK Agent Test — Day 12 Variance")
    print("=" * 60)

    agent = create_agent()
    runner = create_runner(agent)

    user_id = "test_user"
    session_id = "test_day_12"

    # Test 1: Ask about Day 12 variance
    print("\nTest 1: Agent analyzes Day 12...")
    prompt1 = (
        "Analyze the production variance for shoot day 12. "
        "What went wrong, what did it cost, and what should we do tomorrow?"
    )
    response1 = await run_single_prompt(runner, user_id, session_id, prompt1)
    print(f"\nAgent response:\n{response1}\n")

    # Test 2: Ask about a specific scene
    print("\nTest 2: Agent analyzes Scene 12_03...")
    prompt2 = "Tell me specifically about SCENE_12_03. Why did it go over budget?"
    response2 = await run_single_prompt(runner, user_id, session_id, prompt2)
    print(f"\nAgent response:\n{response2}\n")

    print("\n" + "=" * 60)
    print("Story 3 tests complete")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())