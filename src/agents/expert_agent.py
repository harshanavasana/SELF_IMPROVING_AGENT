from google import adk
import httpx  # Use httpx for asynchronous requests
import os
import asyncio
from src.models.ollama_model import OllamaLlm

# Initialize Ollama Model
# Use env var or default to qwen2.5-coder:3b
ollama_model_name = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")
ollama_model = OllamaLlm(model=ollama_model_name)

from src.tools.expert_repl import run_expert_code

async def remote_expert_worker(query: str, snippet: str = None, instruction: str = None) -> str:
    """
    Calls the Ollama instance on the Second Laptop asynchronously.
    By default, this is an 'Expert Node' that can simulate code execution.
    """
    base_url = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    url = f"{base_url}/api/generate" 
    
    # Construct the ReAct / Synthetic Execution Prompt
    if snippet:
        # COMPLEX MODE: Code Simulation
        system_prompt = (
            "You are an Expert Python Execution Node.\n"
            "Your goal is to SIMULATE the execution of the provided Python snippet.\n"
            "Do NOT run the code. Predict the output based on the logic.\n\n"
            "Format your response as a JSON object with these keys:\n"
            "- 'internal_monologue': Step-by-step logic trace.\n"
            "- 'final_output': The simulated stdout or return value.\n"
            "- 'requires_execution': Boolean (true if you are unsure and need to run it).\n"
        )
        user_prompt = f"Instruction: {instruction or 'Analyze this code'}\n\nSnippet:\n```python\n{snippet}\n```"
    else:
        # SIMPLE MODE: General Knowledge
        system_prompt = "You are a helpful expert assistant. Answer the user's question concisely."
        user_prompt = f"Question: {query}"

    payload = {
        "model": os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b"),
        "prompt": f"{system_prompt}\n\n{user_prompt}", 
        "stream": False,
        "format": "json" if snippet else None 
    }
    
    print(f"📡 Sending task to Expect Node (Ollama)...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=60.0)
            if response.status_code == 200:
                result = response.json().get('response')
                
                # Check if the model requested actual execution
                if snippet and '"requires_execution": true' in str(result).lower():
                    print("⚙️ Expert requested ACTUAL execution...")
                    real_output = run_expert_code(snippet)
                    return f"{{ 'simulated': {result}, 'actual_execution': '{real_output}' }}"
                    
                return result
            else:
                return f"ERROR: Ollama returned status {response.status_code}"
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return "REMOTE_CONNECTION_ERROR"

expert_agent = adk.Agent(
    name="Expert_Agent_Ollama",
    instruction="""
    You are a specialized analysis agent running on the secondary worker node.
    1. Receive a text snippet and a query.
    2. Use the 'remote_expert_worker' tool to process the data on the local Ollama instance.
    3. If the answer is not in the snippet, return 'NOT_FOUND'.
    """,
    model=ollama_model,
    # We add the worker function as a tool so the agent can trigger the network call
    tools=[remote_expert_worker]
)