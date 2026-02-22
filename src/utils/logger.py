import json
import os
from datetime import datetime

def log_trajectory_step(agent_name, action, observation, depth):
    """Logs the thought-action-observation loop for visual tracing."""
    
    # Ensure the traces directory exists so the code doesn't crash
    if not os.path.exists("traces"):
        os.makedirs("traces")
        print("📂 Created 'traces/' folder for trajectory logging.")

    entry = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent_name,
        "depth": depth,
        "action": action,
        "observation": observation
    }
    
    # Use a single filename for the session to keep data together
    log_filename = f"traces/trajectory_{datetime.now().strftime('%Y%m%d')}.json"
    
    # Save to the traces/ folder
    with open(log_filename, "a") as f:
        f.write(json.dumps(entry) + "\n")
    
    # Visual feedback for your terminal during the demo
    indent = "  " * depth
    print(f"{indent}📍 [{agent_name} - Depth {depth}]: {action[:50]}...")

# Example of how it will look in your logs:
# log_trajectory_step("Planner", "Decomposing 10M tokens", "Found 5 key chapters", 0)