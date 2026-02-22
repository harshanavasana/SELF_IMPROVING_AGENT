import requests
import json

def call_remote_ollama(prompt, model_name="phi3"):
    """
    Sends a sub-task to the Ollama server on the Second Windows PC.
    """
    # REPLACE THIS with the IPv4 Address you found on the Second PC
    SECOND_PC_IP = "10.0.62.105" 
    url = f"http://{SECOND_PC_IP}:11434/api/generate"
    
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False # Set to False to get a single clean JSON response
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        if response.status_code == 200:
            return response.json().get('response')
        else:
            return f"Error: Server returned status {response.status_code}"
    except Exception as e:
        return f"Network Error: Could not reach Second Laptop. {e}"