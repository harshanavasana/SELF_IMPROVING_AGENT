import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.agents.planner_agent import planner_agent

print("Public attributes/methods of planner_agent:")
for attr in dir(planner_agent):
    if not attr.startswith('_'):
        print(attr)

