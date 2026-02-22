
import os
import sys
import asyncio
from google.genai import types

# Quick script to see what fields are available on FunctionCall
def inspect_types():
    print("🔍 Inspecting Google GenAI Types...")
    
    fc = types.FunctionCall(name="test_tool", args={"param": "value"})
    print(f"FunctionCall Dir: {dir(fc)}")
    
    # Check if there is any hidden ID field or if we can attach one
    if hasattr(fc, 'id'):
        print(f"✅ FunctionCall has 'id' field: {fc.id}")
    else:
        print("❌ FunctionCall DOES NOT have 'id' field")

    # Check Part
    p = types.Part(function_call=fc)
    print(f"Part Dir: {dir(p)}")

if __name__ == "__main__":
    inspect_types()
