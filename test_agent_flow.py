
import asyncio
import os
import sys
from dotenv import load_dotenv

# Load env vars before imports that initialize agents/models
load_dotenv()

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents.planner_agent import call_evaluator_agent, call_expert_agent

async def test_agent_execution():
    print("🔍 Testing Agent Execution Wrappers...")
    
    # Test Evaluator
    print("\n[1] Testing Evaluator Agent (Groq)...")
    try:
        result = await call_evaluator_agent("The critical ingredient is Chili Peppers.")
        print(f"✅ Evaluator Result: {result[:100]}...")
    except Exception as e:
        print(f"❌ Evaluator Failed: {e}")
        import traceback
        traceback.print_exc()

    # Test Expert (Ollama - might fail if not running, but good to check connection)
    print("\n[2] Testing Expert Agent (Ollama)...")
    try:
        # We expect this might fail if Ollama isn't running, but we want to see IF it fails gracefully
        # or if the CODE itself crashes.
        result = await call_expert_agent("What is the ingredient?")
        print(f"✅ Expert Result: {result}")
    except Exception as e:
        print(f"⚠️ Expert Agent Check (Likely connection error if Ollama off): {e}")

if __name__ == "__main__":
    asyncio.run(test_agent_execution())
