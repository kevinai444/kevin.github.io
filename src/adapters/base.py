from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from ..config import ClientConfig


class ProviderAdapter(ABC):
    @abstractmethod
    def get_base_url(self) -> str:
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        pass

    def get_default_headers(self) -> Dict[str, str]:
        return {}

    def transform_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return params

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        return response

    def get_auth_header(self, api_key: str) -> Dict[str, str]:
        return {"Authorization": f"Bearer {api_key}"}

    def create_config(
        self,
        api_key: str,
        model: str,
        **kwargs: Any,
    ) -> ClientConfig:
        base_url = kwargs.pop("base_url", self.get_base_url())
        headers = {**self.get_default_headers(), **kwargs.pop("headers", {})}
        headers.update(self.get_auth_header(api_key))
        
        return ClientConfig(
            api_key=api_key,
            base_url=base_url,
            model=model,
            headers=headers,
            **kwargs,
        )
