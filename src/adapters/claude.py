from typing import Dict, Any, List
from .base import ProviderAdapter


class ClaudeAdapter(ProviderAdapter):
    def get_base_url(self) -> str:
        return "https://api.anthropic.com/v1"

    def get_provider_name(self) -> str:
        return "claude"

    def get_auth_header(self, api_key: str) -> Dict[str, str]:
        return {"x-api-key": api_key}

    def get_default_headers(self) -> Dict[str, str]:
        return {
            "anthropic-version": "2023-06-01",
        }

    def transform_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        messages = params.get("messages", [])
        system_prompt = None
        filtered_messages = []
        
        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                filtered_messages.append(msg)
        
        transformed = {
            "model": params.get("model", "claude-3-opus-20240229"),
            "messages": filtered_messages,
            "max_tokens": params.get("max_tokens", 1024),
        }
        
        if system_prompt:
            transformed["system"] = system_prompt
        
        if "temperature" in params:
            transformed["temperature"] = params["temperature"]
        
        if "stream" in params:
            transformed["stream"] = params["stream"]
        
        return transformed

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        if "content" not in response:
            return response
        
        content_blocks = response["content"]
        text = " ".join(
            block.get("text", "")
            for block in content_blocks
            if block.get("type") == "text"
        )
        
        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": text,
                },
                "finish_reason": response.get("stop_reason", "stop"),
            }],
            "model": response.get("model", ""),
            "usage": response.get("usage", {}),
        }
