from google import adk
from google.adk.sessions import InMemorySessionService
from google.genai import types
import os
import sys
from dotenv import load_dotenv
import asyncio
from src.utils.code_logger import log_code_generation

# Load environment variables
load_dotenv()

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Force UTF-8 encoding for stdout/stderr (replaces PYTHONIOENCODING env var)
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

from src.agents.planner_agent import planner_agent
from src.agents.expert_agent import expert_agent
from src.utils.evaluator_agent import evaluator_agent

async def async_run_rlm(user_query):
    """Async version to properly handle session creation and streaming events"""
    session_service = InMemorySessionService()
    
    app_name = "rlm_visualizer"
    user_id = "demo_user"
    session_id = "rlm_presentation_01"
    
    # Initialize the session
    await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id
    )
    
    # Initialize the Runner
    runner = adk.Runner(
        app_name=app_name,
        agent=planner_agent,
        session_service=session_service
    )
    
    # Prepare the message content
    new_message = types.Content(
        role="user",
        parts=[types.Part(text=user_query)]
    )
    
    all_responses = []

    # FIXED: All arguments are now passed as keywords to avoid Pylance errors
    # ... inside async for event in runner.run_async(...)
    
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=new_message
    ):


        if hasattr(event, 'text') and event.text:
            all_responses.append(event.text)
            print(f"Thinking: {event.text[:100]}...")

        # 2. Capture text from the Model Turn (The "Final Answer" usually lives here)
        elif hasattr(event, 'model_turn') and event.model_turn:
            # Check if it has 'parts' (Common in Gemini/ADK)
            for part in event.model_turn.parts:
                if hasattr(part, 'text'):
                    all_responses.append(part.text)
                    print(f"Final Part Captured: {part.text[:50]}...")
        
        # 3. Capture Tool Calls (For your JSON Logging)
        # 3. Capture Tool Calls (For your JSON Logging)
        # Check if event has function calls (ADK standard)
        function_calls = event.get_function_calls()
        if function_calls:
            for fc in function_calls:
                # Log the function call as the "snippet"
                log_code_generation(prompt=user_query, python_code=f"{fc.name}({fc.args})")
                print(f"[LOGGED] Tool '{fc.name}' call saved to JSON")

        # --- RESPONSE EXTRACTION ---
        # --- RESPONSE EXTRACTION ---
        if hasattr(event, 'content') and event.content:
             # Handle Google GenAI Content type
             if hasattr(event.content, 'parts'):
                 for part in event.content.parts:
                     if hasattr(part, 'text') and part.text:
                         all_responses.append(part.text)
                         print(f"Thinking: {part.text[:100]}...")
        
        elif hasattr(event, 'text') and event.text:
            all_responses.append(event.text)
            print(f"Thinking: {event.text[:100]}...")
        elif hasattr(event, 'model_turn') and event.model_turn:
            turn_text = str(event.model_turn)
            all_responses.append(turn_text)

    return all_responses[-1] if all_responses else "Analysis complete, but no text response generated."

def run_improved_rlm(user_query):
    print("\n" + "="*50)
    print("🚀 INITIALIZING DISTRIBUTED RLM TRAJECTORY")
    print("--- Primary PC: Root Planner (Gemini 1.5 Pro) ---")
    print("--- Secondary PC: Expert Worker (Ollama/Phi-3) ---")
    print("="*50 + "\n")
    
    try:
        # Properly entry into the async loop
        result = asyncio.run(async_run_rlm(user_query))
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"CRITICAL_WORKFLOW_ERROR: {e}"

if __name__ == "__main__":
    # test_query = "Whos is the prime minister of india?"
    print("Enter your query: ", end="", flush=True)
    test_query = sys.stdin.readline().strip()
    # If empty, default to the question
    if not test_query:
        test_query = "Whos is the prime minister of india?"

    print(f"User Query: {test_query}")
    final_result = run_improved_rlm(test_query)
    
    print("\n" + "="*50)
    print(f"FINAL VERIFIED ANSWER:")
    print(final_result)
    print("="*50)