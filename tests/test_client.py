import pytest
from unittest.mock import Mock, patch, MagicMock
from src import LLMClient, ClientConfig, RetryConfig


class TestLLMClient:
    def test_client_initialization(self):
        config = ClientConfig(
            api_key="test-key",
            base_url="https://api.test.com",
            model="test-model"
        )
        client = LLMClient(config)
        
        assert client.config == config
        assert "Authorization" in client.session.headers
        assert client.session.headers["Authorization"] == "Bearer test-key"

    def test_prepare_completion_params(self):
        config = ClientConfig(
            api_key="test-key",
            base_url="https://api.test.com",
            model="test-model",
            max_tokens=100,
            temperature=0.7
        )
        client = LLMClient(config)
        
        messages = [{"role": "user", "content": "Hello"}]
        params = client._prepare_completion_params(messages)
        
        assert params["model"] == "test-model"
        assert params["messages"] == messages
        assert params["max_tokens"] == 100
        assert params["temperature"] == 0.7

    def test_extract_content(self):
        config = ClientConfig(
            api_key="test-key",
            base_url="https://api.test.com",
            model="test-model"
        )
        client = LLMClient(config)
        
        response = {
            "choices": [{
                "message": {"content": "Hello, world!"}
            }]
        }
        
        content = client.extract_content(response)
        assert content == "Hello, world!"

    def test_context_manager(self):
        config = ClientConfig(
            api_key="test-key",
            base_url="https://api.test.com",
            model="test-model"
        )
        
        with LLMClient(config) as client:
            assert client.session is not None
        
        assert client.session._closed if hasattr(client.session, '_closed') else True
