import asyncio
import os
import sys
import asyncio
import json
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google.adk.models.llm_request import LlmRequest
from google.genai import types
from src.models.groq_model import GroqLlm

async def verify_tool_history():
    print("🔍 Verifying Tool History ID Matching...")
    
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("❌ GROQ_API_KEY not found")
        return

    try:
        model = GroqLlm(model="llama-3.3-70b-versatile")
        
        # Construct a history with a tool call and response
        # 1. User asks question
        # 2. Model calls tool
        # 3. Tool returns response
        
        # We manually construct the message history logic that ADK would produce
        
        parts_call = [types.Part(function_call=types.FunctionCall(name="test_tool", args={"param": "value"}))]
        parts_resp = [types.Part(function_response=types.FunctionResponse(name="test_tool", response={"result": "success"}))]
        
        history = [
            types.Content(role="user", parts=[types.Part(text="Call the test tool.")]),
            types.Content(role="model", parts=parts_call),
            types.Content(role="tool", parts=parts_resp) # ADK uses 'function' role sometimes, but let's test generic
        ]
        
        request = LlmRequest(
            contents=history,
            config=types.GenerateContentConfig(temperature=0.1)
        )
        
        print("⏳ Processing history conversion internals...")
        # We can inspect the private method output to see if IDs match!
        messages = model._convert_request_to_messages(request)
        
        print("\n📝 Generated Messages Payload:")
        found_call_id = None
        found_resp_id = None
        
        for msg in messages:
            print(f"  Role: {msg['role']}")
            if "tool_calls" in msg:
                for tc in msg["tool_calls"]:
                    print(f"    Tool Call ID: {tc['id']} (Name: {tc['function']['name']})")
                    found_call_id = tc['id']
            if "tool_call_id" in msg:
                print(f"    Tool Resp ID: {msg['tool_call_id']} (Name: {msg['name']})")
                found_resp_id = msg['tool_call_id']
                
        if found_call_id and found_resp_id:
            if found_call_id == found_resp_id:
                print(f"\n✅ SUCCESS: IDs Match! ({found_call_id})")
            else:
                print(f"\n❌ FAILURE: IDs Do Not Match! Call={found_call_id}, Resp={found_resp_id}")
        else:
            print("\n⚠️ Could not find both call and response to compare.")

        # Now try to actually send it to Groq to see if they accept it
        print("\n⏳ Sending to Groq API...")
        async for chunk in model.generate_content_async(request):
            if chunk.content:
                print(f"✅ Groq Accepted History! Response: {chunk.content.parts[0].text[:50]}...")
            if chunk.error_message:
                print(f"❌ Groq Error: {chunk.error_message}")

    except Exception as e:
        print(f"\n❌ Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify_tool_history())
