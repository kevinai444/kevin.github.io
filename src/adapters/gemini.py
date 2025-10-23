from typing import Dict, Any, List
from .base import ProviderAdapter


class GeminiAdapter(ProviderAdapter):
    def get_base_url(self) -> str:
        return "https://generativelanguage.googleapis.com/v1beta"

    def get_provider_name(self) -> str:
        return "gemini"

    def get_auth_header(self, api_key: str) -> Dict[str, str]:
        return {}

    def transform_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        messages = params.get("messages", [])
        contents = []
        
        for msg in messages:
            role = msg["role"]
            if role == "system":
                contents.append({
                    "role": "user",
                    "parts": [{"text": f"System: {msg['content']}"}]
                })
            elif role == "assistant":
                contents.append({
                    "role": "model",
                    "parts": [{"text": msg["content"]}]
                })
            else:
                contents.append({
                    "role": "user",
                    "parts": [{"text": msg["content"]}]
                })
        
        transformed = {
            "contents": contents,
        }
        
        generation_config = {}
        if "temperature" in params:
            generation_config["temperature"] = params["temperature"]
        if "max_tokens" in params:
            generation_config["maxOutputTokens"] = params["max_tokens"]
        
        if generation_config:
            transformed["generationConfig"] = generation_config
        
        return transformed

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        if "candidates" not in response:
            return response
        
        candidates = response["candidates"]
        if not candidates:
            return {"choices": []}
        
        choices = []
        for candidate in candidates:
            content = candidate.get("content", {})
            parts = content.get("parts", [])
            text = " ".join(part.get("text", "") for part in parts)
            
            choices.append({
                "message": {
                    "role": "assistant",
                    "content": text,
                },
                "finish_reason": candidate.get("finishReason", "stop"),
            })
        
        return {
            "choices": choices,
            "model": response.get("modelVersion", ""),
        }
