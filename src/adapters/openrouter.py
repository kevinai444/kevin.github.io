from typing import Dict, Any
from .base import ProviderAdapter


class OpenRouterAdapter(ProviderAdapter):
    def get_base_url(self) -> str:
        return "https://openrouter.ai/api/v1"

    def get_provider_name(self) -> str:
        return "openrouter"

    def get_default_headers(self) -> Dict[str, str]:
        return {
            "HTTP-Referer": "https://github.com/llm-client",
            "X-Title": "LLM Client",
        }

    def transform_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        transformed = params.copy()
        
        if "route" in params:
            transformed["route"] = params["route"]
        
        return transformed

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        return response
