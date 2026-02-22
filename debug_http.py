import requests
import sys

url = "http://10.0.60.188:11434/"

print(f"🔍 Testing HTTP connection to {url}...")

try:
    response = requests.get(url, timeout=5)
    print(f"✅ Success! Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except requests.exceptions.ConnectionError as e:
    print(f"❌ Connection Error: {e}")
    print("Possible causes: Firewall or Ollama not listening on 0.0.0.0")
except requests.exceptions.Timeout:
    print("❌ Timeout: Request timed out after 5 seconds.")
    print("Possible cause: Firewall dropping packets.")
except Exception as e:
    print(f"❌ Exception: {type(e).__name__}: {e}")
