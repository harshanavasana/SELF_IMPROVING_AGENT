
import os
import sys
import requests
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def verify():
    print("🔍 Verifying RLM Visualizer Setup...")
    
    # 1. Check Environment Variables
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not found in .env")
    else:
        print(f"✅ GROQ_API_KEY found: {api_key[:4]}...{api_key[-4:]}")

    # 2. Check Dependencies
    try:
        import google.adk
        import google.generativeai
        import regex
        print("✅ Dependencies imported successfully")
    except ImportError as e:
        print(f"❌ Dependency missing: {e}")
        return

    # 3. Check Ollama Connection
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    try:
        print(f"Testing Ollama connection at {ollama_host}...")
        # Simple verify by listing tags or just checking version if possible, but generate is safer endpoint to ping
        # We can just check if the server is up
        r = requests.get(ollama_host)
        if r.status_code == 200:
            print("✅ Ollama is reachable")
        else:
             print(f"⚠️ Ollama reachable but returned {r.status_code}")
    except Exception as e:
        print(f"⚠️ Ollama not reachable at {ollama_host}. (Is it running? 'ollama serve')")
        print(f"   Error: {e}")

    # 4. Check Corpus File
    corpus_path = os.path.join(os.path.dirname(__file__), 'data', 'document_corpus.txt')
    if os.path.exists(corpus_path):
         print(f"✅ Corpus found at {corpus_path}")
    else:
         print(f"❌ Corpus NOT found at {corpus_path}")

    # 5. Check Agent Import (checks lazy loading)
    try:
        from src.agents.planner_agent import planner_agent
        print("✅ Planner Agent imported successfully")
    except Exception as e:
        print(f"❌ Failed to import Planner Agent: {e}")

    print("\n✅ Verification Complete.")

if __name__ == "__main__":
    verify()
