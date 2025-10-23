from typing import Dict, Any, Optional, Iterator, List
from .client import LLMClient
from .config import ClientConfig
from .adapters import ProviderAdapter
from .streaming import StreamChunk


class ProviderLLMClient(LLMClient):
    def __init__(self, config: ClientConfig, adapter: ProviderAdapter):
        self.adapter = adapter
        super().__init__(config)

    def _get_provider_name(self) -> str:
        return self.adapter.get_provider_name()

    def _prepare_completion_params(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ) -> Dict[str, Any]:
        params = super()._prepare_completion_params(messages, **kwargs)
        return self.adapter.transform_request(params)

    def _complete_impl(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ) -> Dict[str, Any]:
        params = self._prepare_completion_params(messages, **kwargs)
        response = self._make_request("POST", "/chat/completions", params)
        response_data = response.json()
        return self.adapter.transform_response(response_data)


def create_client(
    provider: str,
    api_key: str,
    model: str,
    **kwargs: Any,
) -> LLMClient:
    from .adapters import (
        OpenRouterAdapter,
        GLMAdapter,
        GeminiAdapter,
        ClaudeAdapter,
    )
    
    provider_map = {
        "openrouter": OpenRouterAdapter,
        "glm": GLMAdapter,
        "gemini": GeminiAdapter,
        "claude": ClaudeAdapter,
    }
    
    if provider.lower() == "openai":
        config = ClientConfig(
            api_key=api_key,
            base_url=kwargs.pop("base_url", "https://api.openai.com/v1"),
            model=model,
            **kwargs,
        )
        return LLMClient(config)
    
    adapter_class = provider_map.get(provider.lower())
    if not adapter_class:
        raise ValueError(f"Unknown provider: {provider}")
    
    adapter = adapter_class()
    config = adapter.create_config(api_key, model, **kwargs)
    return ProviderLLMClient(config, adapter)
