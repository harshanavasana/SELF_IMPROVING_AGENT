
import os
import logging
import json
from typing import AsyncGenerator
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types
from groq import AsyncGroq

logger = logging.getLogger(__name__)

class GroqLlm(BaseLlm):
    """Adapter for Groq Models to work with Google ADK."""
    
    # Define fields required by Pydantic model
    api_key: str = ""
    client: AsyncGroq = None

    class Config:
        arbitrary_types_allowed = True

    def __init__(self, model: str = "llama-3.3-70b-versatile", **data):
        super().__init__(model=model, **data)
        self.api_key = os.getenv("GROQ_API_KEY", "")
        if not self.api_key:
            logger.warning("GROQ_API_KEY not found in environment variables.")
        self.client = AsyncGroq(api_key=self.api_key)

    def _convert_schema_to_dict(self, schema):
        if not schema:
            return {}
        
        # If it's already a dict, return it (but check properties recursively if needed)
        if isinstance(schema, dict):
            return schema

        # Handle google.genai.types.Schema object
        # We manually build the dict to ensure Enums are converted to strings
        schema_dict = {}
        
        if hasattr(schema, 'type'):
            val = schema.type
            
            # Explicit mapping for google.genai.types.Type
            # This fixes the issue where it was converting to "Type.INTEGER" string instead of "integer"
            if val == types.Type.STRING:
                schema_dict["type"] = "string"
            elif val == types.Type.INTEGER:
                schema_dict["type"] = "integer"
            elif val == types.Type.NUMBER:
                schema_dict["type"] = "number"
            elif val == types.Type.BOOLEAN:
                schema_dict["type"] = "boolean"
            elif val == types.Type.ARRAY:
                schema_dict["type"] = "array"
            elif val == types.Type.OBJECT:
                schema_dict["type"] = "object"
            else:
                # Fallback for other cases or if it's already a correct string/value
                if hasattr(val, 'value'): val = val.value
                if hasattr(val, 'name'): val = val.name 
                schema_dict["type"] = str(val).lower() if val else "string"

        if hasattr(schema, 'description') and schema.description:
            schema_dict["description"] = schema.description
            
        if hasattr(schema, 'properties') and schema.properties:
            schema_dict["properties"] = {
                k: self._convert_schema_to_dict(v) for k, v in schema.properties.items()
            }
            
        if hasattr(schema, 'required') and schema.required:
            schema_dict["required"] = schema.required
            
        if hasattr(schema, 'items') and schema.items:
            schema_dict["items"] = self._convert_schema_to_dict(schema.items)

        if hasattr(schema, 'enum') and schema.enum:
            schema_dict["enum"] = schema.enum

        return schema_dict




    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        
        try:
            messages = self._convert_request_to_messages(llm_request)

            # Convert ADK tools to Groq/OpenAI format
            groq_tools = []
            if llm_request.config and llm_request.config.tools:
                for tool in llm_request.config.tools:
                    # ADK tools usually come as FunctionDeclaration objects or similar inside the tool wrapper
                    # We need to flatten them. 
                    # Note: This implementation assumes llm_request.tools contains google.genai.types.Tool objects
                    if hasattr(tool, 'function_declarations'):
                        for func in tool.function_declarations:
                            # Convert schema to dict explicitly
                            parameters_dict = self._convert_schema_to_dict(func.parameters) if func.parameters else {}
                            
                            groq_tools.append({
                                "type": "function",
                                "function": {
                                    "name": func.name,
                                    "description": func.description,
                                    "parameters": parameters_dict
                                }
                            })

            # Prepare API call arguments
            api_kwargs = {
                "messages": messages,
                "model": self.model,
                "temperature": llm_request.config.temperature if llm_request.config else 0.7,
                # "stream": False # Explicitly NOT streaming for now to simplify debugging
            }
            
            if groq_tools:
                api_kwargs["tools"] = groq_tools
                api_kwargs["tool_choice"] = "auto"
            
            completion = await self.client.chat.completions.create(**api_kwargs)
            
            response_message = completion.choices[0].message
            
            # 1. Handle Tool Calls
            if response_message.tool_calls:
                function_calls_parts = []
                for tool_call in response_message.tool_calls:
                     function_calls_parts.append(
                         types.Part(
                             function_call=types.FunctionCall(
                                 name=tool_call.function.name,
                                 args=json.loads(tool_call.function.arguments)
                             )
                         )
                     )
                
                content = types.Content(
                    role="model",
                    parts=function_calls_parts
                )
                
                yield LlmResponse(
                    content=content,
                    finish_reason="STOP",
                    model_version=self.model
                )

            # 2. Handle Text Response
            elif response_message.content:
                content = types.Content(
                role="model",
                parts=[types.Part(text=response_message.content)]
                )
                
                yield LlmResponse(
                    content=content,
                    finish_reason="STOP",
                    model_version=self.model
                )
            else:
                 # Fallback for empty
                 yield LlmResponse(
                     content=types.Content(role="model", parts=[types.Part(text="")]),
                     finish_reason="STOP"
                 )

        except Exception as e:
            logger.error(f"Groq API Error: {e}")
            import traceback
            traceback.print_exc()
            # Yield error response
            yield LlmResponse(
                error_code="GROQ_ERROR",
                error_message=str(e)
            )

    def _convert_request_to_messages(self, llm_request: LlmRequest):
        messages = []
        
        # System instruction
        if llm_request.config and llm_request.config.system_instruction:
            sys_inst = llm_request.config.system_instruction
            content = ""
            if isinstance(sys_inst, str):
                content = sys_inst
            elif hasattr(sys_inst, 'parts'):
                 content = "\n".join([p.text for p in sys_inst.parts if p.text])
            
            if content:
                messages.append({"role": "system", "content": content})

        # We use a FIFO queue to match function calls to their responses.
        # Since ADK doesn't persist IDs, we assume strict ordering:
        # The first response for 'foo' corresponds to the first call for 'foo'.
        # actually, a simple list of pending calls (ids) is usually enough if we trust the order.
        
        # Map: function_name -> list of IDs pending response
        pending_tool_calls = {} 
        
        call_counter = 0

        # Chat history
        for content in llm_request.contents:
            role = "user"
            if content.role == "model": role = "assistant"
            elif content.role == "function": role = "tool" 
            elif content.role == "tool": role = "tool" # Handle explicit tool role if present
            
            text = ""
            tool_calls = []

            if content.parts:
                # 1. Collect Text
                text_parts = [p.text for p in content.parts if p.text]
                if text_parts:
                    text = "".join(text_parts)
                
                # 2. Handle Function Calls (Model -> User)
                for p in content.parts:
                    if hasattr(p, 'function_call') and p.function_call:
                        # Generate Unique ID
                        call_id = f"call_{p.function_call.name}_{call_counter}"
                        call_counter += 1
                        
                        # Store in pending queue
                        if p.function_call.name not in pending_tool_calls:
                            pending_tool_calls[p.function_call.name] = []
                        pending_tool_calls[p.function_call.name].append(call_id)
                        
                        tool_calls.append({
                            "id": call_id,
                            "type": "function",
                            "function": {
                                "name": p.function_call.name,
                                "arguments": json.dumps(p.function_call.args)
                            }
                        })

                # 3. Handle Function Responses (User -> Model)
                # Responses are usually separate messages in OpenAI format, but ADK might group them?
                # OpenAI requires 1 message per tool response. ADK content might have multiple parts.
                
                # We need to buffer them and emit separate messages if there are multiple responses
                response_parts = [p for p in content.parts if hasattr(p, 'function_response') and p.function_response]
                
                if response_parts:
                    # If this message contains responses, it shouldn't have text or calls usually, 
                    # but if it does, the text must come BEFORE the tool responses in a separate message?
                    # Groq/OpenAI expects:
                    # Msg A (Assistant): calls
                    # Msg B (Tool): resp 1
                    # Msg C (Tool): resp 2
                    
                    # If we already built a 'text' message or 'tool_calls' message above, emit it first.
                    if text or tool_calls:
                        msg = {"role": role}
                        if text: msg["content"] = text
                        if tool_calls: msg["tool_calls"] = tool_calls
                        messages.append(msg)
                        # Reset for the responses
                        text = "" 
                        tool_calls = []
                    
                    # Now emit separate messages for each response
                    for p in response_parts:
                        fname = p.function_response.name
                        
                        # Find the matching ID
                        if fname in pending_tool_calls and pending_tool_calls[fname]:
                            # Pop the oldest one (FIFO)
                            call_id = pending_tool_calls[fname].pop(0)
                        else:
                            # Fallback if history is incomplete or mismatched
                            call_id = f"call_{fname}_unknown"
                            logger.warning(f"Found orphan tool response for {fname}, inventing ID {call_id}")

                        messages.append({
                            "role": "tool",
                            "tool_call_id": call_id,
                            "name": fname,
                            "content": json.dumps(p.function_response.response)
                        })
                    
                    # Skip the standard append at the end of loop since we handled it here
                    continue 

            # Append the main message if it has text OR tool_calls (and wasn't handled by response logic)
            if text or tool_calls:
                msg = {"role": role}
                if text: msg["content"] = text
                if tool_calls: 
                    msg["tool_calls"] = tool_calls
                    if not text: msg["content"] = None 
                
                messages.append(msg)
                
        return messages
