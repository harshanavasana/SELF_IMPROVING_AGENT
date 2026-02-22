import sys
import os
import inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.agents.planner_agent import planner_agent

print(f"Signature of run_async: {inspect.signature(planner_agent.run_async)}")
