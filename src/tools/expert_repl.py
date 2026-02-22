import sys
import io
import contextlib

class ExpertREPL:
    """
    A persistent Python REPL for the Expert Agent.
    Maintains variable state across multiple execution calls.
    """
    def __init__(self):
        self.global_context = {}
        # Pre-populate with useful modules if needed
        self.execute_code("import math\nimport datetime")

    def execute_code(self, snippet: str) -> str:
        """
        Executes a Python snippet in the persistent global context.
        Captures stdout and returns it.
        """
        stdout_capture = io.StringIO()
        
        try:
            with contextlib.redirect_stdout(stdout_capture):
                # exec() executes the code in the provided dictionary
                exec(snippet, self.global_context)
            
            output = stdout_capture.getvalue()
            return output.strip() if output else "Code executed successfully (No Output)."
            
        except Exception as e:
            return f"❌ Execution Error: {e}"

# Global Singleton Instance for this worker process
expert_repl = ExpertREPL()

def run_expert_code(snippet: str) -> str:
    """Helper function to run code on the singleton REPL."""
    return expert_repl.execute_code(snippet)
