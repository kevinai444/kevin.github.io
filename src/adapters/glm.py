from typing import Dict, Any
from .base import ProviderAdapter


class GLMAdapter(ProviderAdapter):
    def get_base_url(self) -> str:
        return "https://open.bigmodel.cn/api/paas/v4"

    def get_provider_name(self) -> str:
        return "glm"

    def get_auth_header(self, api_key: str) -> Dict[str, str]:
        return {"Authorization": f"Bearer {api_key}"}

    def transform_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        transformed = params.copy()
        
        if "model" in transformed:
            model = transformed["model"]
            if not model.startswith("glm-"):
                transformed["model"] = f"glm-{model}"
        
        return transformed

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        return response
