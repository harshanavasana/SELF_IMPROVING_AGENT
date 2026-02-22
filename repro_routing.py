import asyncio
import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Add user site packages to path (where pip installed dependencies)
import site
user_site = site.getusersitepackages()
if user_site not in sys.path:
    sys.path.append(user_site)
# Also add the specific 3.14 path if site.getusersitepackages() doesn't cover it
hardcoded_site = os.path.expandvars(r'%APPDATA%\Python\Python314\site-packages')
if os.path.exists(hardcoded_site) and hardcoded_site not in sys.path:
    sys.path.append(hardcoded_site)

# Load env vars first
from dotenv import load_dotenv
load_dotenv()

from src.agents.planner_agent import planner_agent
from google import adk
from google.genai import types

from google.adk.sessions import InMemorySessionService

async def test_routing():
    print("--------------------------------------------------------------------------------")
    print("Testing Agent Routing Logic")
    print("--------------------------------------------------------------------------------")
    
    # Initialize session service
    session_service = InMemorySessionService()
    app_name = "repro_app"
    user_id = "repro_user"
    session_id = "repro_session_01"

    await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id
    )
    
    print(f"DEBUG: planner_agent type: {type(planner_agent)}")
    print(f"DEBUG: planner_agent: {planner_agent}")

    # Test case 1: Complex query (should use code generator)
    complex_query = "What is the precipitation in 2017?"
    print(f"\nUser Query: {complex_query}")
    
    # We use the runner to simulate the full flow
    runner = adk.Runner(
        app_name=app_name,
        agent=planner_agent,
        session_service=session_service
    )
    
    print(f"Expectation: Should generate code and read context.")
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(role="user", parts=[types.Part(text=complex_query)])
    ):
        if hasattr(event, 'function_calls'):
            for fc in event.function_calls:
                print(f"  -> Tool Call: {fc.name}")
        if hasattr(event, 'text') and event.text:
             print(f"  -> Response: {event.text[:50]}...")

    # Test case 2: Simple query (should use expert agent)
    simple_query = "What is AI?"
    print(f"\nUser Query: {simple_query}")
    print(f"Expectation: Should call expert agent (Ollama).")
    
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(role="user", parts=[types.Part(text=simple_query)])
    ):
        if hasattr(event, 'function_calls'):
            for fc in event.function_calls:
                print(f"  -> Tool Call: {fc.name}")
        if hasattr(event, 'text') and event.text:
             print(f"  -> Response: {event.text[:50]}...")

if __name__ == "__main__":
    asyncio.run(test_routing())
