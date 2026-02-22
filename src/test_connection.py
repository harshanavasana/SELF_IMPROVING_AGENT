# test_connection.py
from src.utils.network_worker import call_remote_ollama

print("📡 Pinging Second Laptop...")
result = call_remote_ollama("Who are you?")

if "Network Error" in result:
    print(result)
    print("❌ Check: Is the Second PC on the same WiFi? Is the Firewall off?")
else:
    print(f"✅ Second Laptop Responded: {result}")