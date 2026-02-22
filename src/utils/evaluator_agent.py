from google import adk
from src.models.groq_model import GroqLlm
from google.genai import types
from google.adk.models.llm_request import LlmRequest

# Initialize Groq Model
groq_model = GroqLlm(model="llama-3.3-70b-versatile")

evaluator_instruction = """
    You are a Quality Assurance specialist.
    Compare the 'Expert Sub-Response' against the 'Original Sub-Task'.
    1. Check for accuracy and grounding in the snippet.
    2. Ensure the response is concise and directly answers the query.
    3. Output a score from 1-10.
    """

evaluator_agent = adk.Agent(
    name="Evaluator_Agent",
    instruction=evaluator_instruction,
    model=groq_model
)

async def run_evaluator(content: str) -> str:
    """
    Directly calls the Groq model with the evaluator instructions.
    Avoids LlmAgent.run() overhead and context issues.
    """
    # Construct the request manually to bypass Agent execution loop
    request = LlmRequest(
        contents=[types.Content(role="user", parts=[types.Part(text=f"INPUT TO EVALUATE: {content}")])],
        config=types.GenerateContentConfig(
            system_instruction=types.Content(parts=[types.Part(text=evaluator_instruction)])
        )
    )
    
    response_text = ""
    try:
        async for chunk in groq_model.generate_content_async(request):
            if chunk.content and chunk.content.parts:
                for part in chunk.content.parts:
                    if part.text:
                        response_text += part.text
        return response_text if response_text else "No response from evaluator."
    except Exception as e:
        return f"Evaluator Error: {e}"