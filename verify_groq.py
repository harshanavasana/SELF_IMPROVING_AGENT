
import os
import sys
import asyncio
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google.adk.models.llm_request import LlmRequest
from google.genai import types
from src.models.groq_model import GroqLlm

async def verify_groq():
    print("🔍 Verifying Groq Llm Adapter...")
    
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not found in .env")
        return

    try:
        model = GroqLlm(model="llama-3.3-70b-versatile")
        
        # Simple test query
        user_query = "Hello, assume you are a helpful assistant. Return 'GROQ_CONNECTION_SUCCESSFUL' if you receive this."
        
        # Correctly configure the request using Google GenAI types
        config = types.GenerateContentConfig(
            temperature=0.7
        )
        
        request = LlmRequest(
            contents=[types.Content(role="user", parts=[types.Part(text=user_query)])],
            config=config
        )
        
        print(f"⏳ Sending request to Groq (Model: {model.model})...")
        
        response_text = ""
        async for response in model.generate_content_async(request):
            if response.content and response.content.parts:
                for part in response.content.parts:
                    if part.text:
                        response_text += part.text
                        print(f"chunk: {part.text}")
            elif response.error_message:
                 print(f"❌ Error in response: {response.error_message}")
        
        if response_text:
             print(f"\n✅ Final Response: {response_text}")
        else:
             print("\n⚠️ No text response received (might be empty or filtered)")


    except Exception as e:
        print(f"\n❌ Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify_groq())
