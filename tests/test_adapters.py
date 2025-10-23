import pytest
from src.adapters import (
    OpenRouterAdapter,
    GLMAdapter,
    GeminiAdapter,
    ClaudeAdapter
)


class TestOpenRouterAdapter:
    def test_base_url(self):
        adapter = OpenRouterAdapter()
        assert adapter.get_base_url() == "https://openrouter.ai/api/v1"

    def test_provider_name(self):
        adapter = OpenRouterAdapter()
        assert adapter.get_provider_name() == "openrouter"

    def test_default_headers(self):
        adapter = OpenRouterAdapter()
        headers = adapter.get_default_headers()
        assert "HTTP-Referer" in headers
        assert "X-Title" in headers


class TestGLMAdapter:
    def test_base_url(self):
        adapter = GLMAdapter()
        assert adapter.get_base_url() == "https://open.bigmodel.cn/api/paas/v4"

    def test_provider_name(self):
        adapter = GLMAdapter()
        assert adapter.get_provider_name() == "glm"

    def test_transform_request_with_model_prefix(self):
        adapter = GLMAdapter()
        params = {"model": "4"}
        transformed = adapter.transform_request(params)
        assert transformed["model"] == "glm-4"

    def test_transform_request_model_already_prefixed(self):
        adapter = GLMAdapter()
        params = {"model": "glm-4"}
        transformed = adapter.transform_request(params)
        assert transformed["model"] == "glm-4"


class TestGeminiAdapter:
    def test_base_url(self):
        adapter = GeminiAdapter()
        assert "generativelanguage.googleapis.com" in adapter.get_base_url()

    def test_provider_name(self):
        adapter = GeminiAdapter()
        assert adapter.get_provider_name() == "gemini"

    def test_transform_request(self):
        adapter = GeminiAdapter()
        params = {
            "messages": [
                {"role": "system", "content": "You are helpful"},
                {"role": "user", "content": "Hello"}
            ],
            "temperature": 0.7,
            "max_tokens": 100
        }
        transformed = adapter.transform_request(params)
        
        assert "contents" in transformed
        assert len(transformed["contents"]) == 2
        assert "generationConfig" in transformed

    def test_transform_response(self):
        adapter = GeminiAdapter()
        response = {
            "candidates": [{
                "content": {
                    "parts": [{"text": "Hello there!"}]
                },
                "finishReason": "STOP"
            }]
        }
        transformed = adapter.transform_response(response)
        
        assert "choices" in transformed
        assert len(transformed["choices"]) == 1
        assert transformed["choices"][0]["message"]["content"] == "Hello there!"


class TestClaudeAdapter:
    def test_base_url(self):
        adapter = ClaudeAdapter()
        assert adapter.get_base_url() == "https://api.anthropic.com/v1"

    def test_provider_name(self):
        adapter = ClaudeAdapter()
        assert adapter.get_provider_name() == "claude"

    def test_auth_header(self):
        adapter = ClaudeAdapter()
        headers = adapter.get_auth_header("test-key")
        assert "x-api-key" in headers
        assert headers["x-api-key"] == "test-key"

    def test_default_headers(self):
        adapter = ClaudeAdapter()
        headers = adapter.get_default_headers()
        assert "anthropic-version" in headers

    def test_transform_request_with_system(self):
        adapter = ClaudeAdapter()
        params = {
            "messages": [
                {"role": "system", "content": "You are helpful"},
                {"role": "user", "content": "Hello"}
            ],
            "model": "claude-3",
            "temperature": 0.7
        }
        transformed = adapter.transform_request(params)
        
        assert "system" in transformed
        assert transformed["system"] == "You are helpful"
        assert len(transformed["messages"]) == 1
        assert transformed["messages"][0]["role"] == "user"

    def test_transform_response(self):
        adapter = ClaudeAdapter()
        response = {
            "content": [
                {"type": "text", "text": "Hello there!"}
            ],
            "stop_reason": "end_turn",
            "model": "claude-3"
        }
        transformed = adapter.transform_response(response)
        
        assert "choices" in transformed
        assert len(transformed["choices"]) == 1
        assert transformed["choices"][0]["message"]["content"] == "Hello there!"
        assert transformed["choices"][0]["finish_reason"] == "end_turn"
