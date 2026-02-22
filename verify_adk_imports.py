
import sys
import os

def check_import(module_name):
    print(f"Testing import: {module_name}...")
    try:
        __import__(module_name)
        print(f"✅ {module_name} imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import {module_name}: {e}")
    except Exception as e:
        print(f"❌ Error importing {module_name}: {e}")

print("python executable:", sys.executable)
print("sys.path:", sys.path)

check_import("google.adk")
check_import("google.adk.models.base_llm")
check_import("google.genai")
check_import("google.genai.types")
check_import("groq")
check_import("src.models.groq_model")
