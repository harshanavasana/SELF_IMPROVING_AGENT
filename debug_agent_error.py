import asyncio
import os
import sys
import traceback

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents.planner_agent import planner_agent

async def main():
    print("🔍 Debugging Agent Error...")
    try:
        query = "Hello"
        print(f"Running query: {query}")
        async for chunk in planner_agent.run_async(query):
            print(chunk)
    except Exception:
        with open("error_traceback.txt", "w") as f:
            traceback.print_exc(file=f)
        print("❌ Error captured in error_traceback.txt")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
