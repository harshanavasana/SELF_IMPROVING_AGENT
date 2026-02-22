import asyncio
import os
import sys
from dotenv import load_dotenv
from google import adk
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Load env vars explicitly
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(env_path)

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents.planner_agent import planner_agent

async def verify_full_flow():
    print("🔍 Testing Full Agent Flow (Planner -> Expert)...")
    
    # query that should trigger code simulation/execution
    query = "Create a Python list with the first 5 Fibonacci numbers and calculate their sum. Tell me the result."
    
    print(f"\nUser Query: {query}")
    print("--------------------------------------------------")
    
    try:
        # Create Session Service and Runner (Standard ADK pattern)
        session_service = InMemorySessionService()
        app_name = "verification_test"
        user_id = "tester"
        session_id = "test_session_01"
        
        await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        runner = adk.Runner(
            app_name=app_name,
            agent=planner_agent,
            session_service=session_service
        )

        new_message = types.Content(
            role="user",
            parts=[types.Part(text=query)]
        )

        full_response = ""
        
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message
        ):
            # Capture standard text
            if hasattr(event, 'text') and event.text:
                 print(f"Thinking: {event.text[:50]}...")
                 full_response += event.text
            
            # Capture model turn (final answer often)
            if hasattr(event, 'model_turn') and event.model_turn:
                 for part in event.model_turn.parts:
                     if hasattr(part, 'text') and part.text:
                         full_response += part.text
            
            # Capture tool calls for debugging
            if hasattr(event, 'get_function_calls'):
                fcalls = event.get_function_calls()
                if fcalls:
                    for fc in fcalls:
                        print(f"🛠️ Tool Call: {fc.name}")

        print("\n--------------------------------------------------")
        print(f"✅ Final Response:\n{full_response}")
        
    except Exception as e:
        print(f"❌ Planner Execution Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify_full_flow())
