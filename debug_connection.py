import socket
import sys
import os # Added missing import

host = "10.0.60.188"
port = 11434

print(f"🔍 Testing TCP connection to {host}:{port}...")

try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    result = sock.connect_ex((host, port))
    
    if result == 0:
        print("✅ Success! Port 11434 is OPEN and reachable.")
    else:
        # Get error description
        env_error = os.strerror(result)
        print(f"❌ Failed. Error Code: {result} ({env_error})")
        print("Possible causes:")
        print("1. Firewall on 10.0.60.188 is blocking port 11434.")
        print("2. Ollama is NOT listening on 0.0.0.0 (still on localhost).")
        print("3. Wrong IP address.")
    sock.close()
except Exception as e:
    print(f"❌ Exception: {e}")
