
import sys
import os

# Add project root
sys.path.insert(0, os.getcwd())

from google.adk.models.llm_request import LlmRequest
from google.adk.agents import LlmAgent

# Create a dummy request
req = LlmRequest()
# Inspect request attributes
print("LlmRequest attributes:", dir(req))
if hasattr(req, 'config'):
    print("Config attributes:", dir(req.config))
    if hasattr(req.config, 'tools'):
        print("Config tools:", req.config.tools)

# Inspect how Agent constructs request (mocking run)
print("Agent attributes:", dir(agent))
if hasattr(agent, 'tools'):
    print("Agent tools found:", len(agent.tools))


