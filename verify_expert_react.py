import asyncio
import os
from dotenv import load_dotenv
load_dotenv()

from src.agents.expert_agent import remote_expert_worker

async def main():
    print("🧪 Verifying Expert Agent ReAct Loop...")
    
    # Test Case 1: Simple General Knowledge
    print("\n--- Test Case 1: General Knowledge ---")
    query = "What is the capital of France?"
    result = await remote_expert_worker(query=query)
    print(f"Query: {query}")
    print(f"Result: {result}")
    
    # Test Case 2: Code Simulation
    print("\n--- Test Case 2: Code Simulation ---")
    snippet = "data = [1, 2, 3, 4, 5]\nprint(sum(data))"
    instruction = "Simulate this code and tell me the output."
    result_react = await remote_expert_worker(query="", snippet=snippet, instruction=instruction)
    print(f"Instruction: {instruction}")
    print(f"Snippet: {snippet}")
    print(f"Result (JSON expected): {result_react}")

if __name__ == "__main__":
    asyncio.run(main())
