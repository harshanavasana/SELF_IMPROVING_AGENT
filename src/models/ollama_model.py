
import logging
from typing import AsyncGenerator
import aiohttp
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types

import os  # Added import

logger = logging.getLogger(__name__)

class OllamaLlm(BaseLlm):
    """Adapter for Ollama Models to work with Google ADK."""
    
    base_url: str = "http://localhost:11434"

    def __init__(self, model: str = "phi3", base_url: str = None, **data):
        super().__init__(model=model, **data)
        # Use env var if base_url is not provided, default to localhost
        self.base_url = base_url or os.getenv("OLLAMA_HOST", "http://localhost:11434")

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        
        prompt = self._convert_request_to_prompt(llm_request)
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": llm_request.config.temperature if llm_request.config else 0.7
            }
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{self.base_url}/api/generate", json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        response_text = data.get("response", "")
                        
                        content = types.Content(
                            role="model",
                            parts=[types.Part(text=response_text)]
                        )
                        
                        yield LlmResponse(
                            content=content,
                            finish_reason="STOP",
                            model_version=self.model
                        )
                    else:
                        error_text = await response.text()
                        logger.error(f"Ollama API Error: {response.status} - {error_text}")
                        yield LlmResponse(
                            error_code=str(response.status),
                            error_message=error_text
                        )

        except Exception as e:
            logger.error(f"Ollama Connection Error: {e}")
            yield LlmResponse(
                error_code="OLLAMA_ERROR",
                error_message=str(e)
            )

    def _convert_request_to_prompt(self, llm_request: LlmRequest) -> str:
        # Simple prompt construction for now. 
        # Ideally, use chat templates if Ollama supports /api/chat (it does, but sticking to generate for simplicity if model is base model)
        # But phi3 instruct expects chat format. Let's try to simple concatenation first.
        
        full_prompt = ""
        
        if llm_request.config and llm_request.config.system_instruction:
             sys_inst = llm_request.config.system_instruction
             if isinstance(sys_inst, str):
                 full_prompt += f"System: {sys_inst}\n\n"
             elif hasattr(sys_inst, 'parts'):
                 full_prompt += f"System: {''.join([p.text for p in sys_inst.parts if p.text])}\n\n"

        for content in llm_request.contents:
            role = content.role
            text = "".join([p.text for p in content.parts if p.text])
            full_prompt += f"{role}: {text}\n"
            
        full_prompt += "model: "
        return full_prompt
