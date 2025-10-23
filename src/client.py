from typing import Dict, Any, Optional, Iterator, List
import json
import requests
from .config import ClientConfig
from .errors import normalize_error, LLMError
from .retry import with_retry
from .streaming import StreamChunk, parse_openai_stream_chunk, stream_openai_format
from .batch import BatchCompletionHelper


class LLMClient:
    def __init__(self, config: ClientConfig):
        self.config = config
        self.session = requests.Session()
        self._setup_headers()

    def _setup_headers(self) -> None:
        self.session.headers.update({
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
            **self.config.headers,
        })

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        stream: bool = False,
    ) -> requests.Response:
        url = f"{self.config.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                timeout=self.config.timeout,
                stream=stream,
            )
            response.raise_for_status()
            return response
        except requests.exceptions.Timeout as e:
            raise normalize_error(e, self._get_provider_name(), status_code=None)
        except requests.exceptions.RequestException as e:
            status_code = e.response.status_code if hasattr(e, "response") and e.response else None
            response_data = None
            if hasattr(e, "response") and e.response:
                try:
                    response_data = e.response.json()
                except:
                    pass
            raise normalize_error(e, self._get_provider_name(), status_code, response_data)

    def _get_provider_name(self) -> str:
        return "openai"

    def _prepare_completion_params(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ) -> Dict[str, Any]:
        params = {
            "model": self.config.model,
            "messages": messages,
        }
        
        if self.config.max_tokens:
            params["max_tokens"] = self.config.max_tokens
        if self.config.temperature is not None:
            params["temperature"] = self.config.temperature
        
        params.update(self.config.extra_params)
        params.update(kwargs)
        
        return params

    @property
    def _retry_decorator(self):
        return with_retry(self.config.retry_config)

    def complete(
        self,
        messages: List[Dict[str, str]],
        stream: bool = False,
        **kwargs: Any,
    ) -> Any:
        if stream:
            return self.stream_complete(messages, **kwargs)
        
        return self._retry_decorator(self._complete_impl)(messages, **kwargs)

    def _complete_impl(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ) -> Dict[str, Any]:
        params = self._prepare_completion_params(messages, **kwargs)
        response = self._make_request("POST", "/chat/completions", params)
        return response.json()

    def stream_complete(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ) -> Iterator[StreamChunk]:
        params = self._prepare_completion_params(messages, stream=True, **kwargs)
        
        try:
            response = self._make_request("POST", "/chat/completions", params, stream=True)
            yield from stream_openai_format(response.iter_content(chunk_size=None))
        except Exception as e:
            if not isinstance(e, LLMError):
                raise normalize_error(e, self._get_provider_name())
            raise

    def get_batch_helper(self) -> BatchCompletionHelper:
        return BatchCompletionHelper(self.complete)

    def extract_content(self, response: Dict[str, Any]) -> str:
        if "choices" in response and len(response["choices"]) > 0:
            choice = response["choices"][0]
            if "message" in choice:
                return choice["message"].get("content", "")
            if "text" in choice:
                return choice["text"]
        return ""

    def close(self) -> None:
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
