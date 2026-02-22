import json
import os
from datetime import datetime

LOG_FILE = "data/python_snippets.json"

def log_code_generation(prompt, python_code):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    new_entry = {
        "timestamp": datetime.now().isoformat(),
        "input_prompt": prompt,
        "generated_snippet": str(python_code)
    }
    data = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            try: data = json.load(f)
            except: data = []
    data.append(new_entry)
    with open(LOG_FILE, "w") as f:
        json.dump(data, f, indent=4)