# Contributing to LLM Client

Thank you for your interest in contributing to the LLM Client library!

## Development Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd llm-client
```

2. Install dependencies:
```bash
pip install -r requirements.txt
pip install pytest
```

3. Run tests to ensure everything works:
```bash
python3 -m pytest tests/ -v
```

## Adding a New Provider

To add support for a new LLM provider:

1. Create a new adapter in `src/adapters/`:

```python
from typing import Dict, Any
from .base import ProviderAdapter


class MyProviderAdapter(ProviderAdapter):
    def get_base_url(self) -> str:
        return "https://api.myprovider.com/v1"

    def get_provider_name(self) -> str:
        return "myprovider"

    def get_auth_header(self, api_key: str) -> Dict[str, str]:
        return {"Authorization": f"Bearer {api_key}"}

    def transform_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        # Transform from OpenAI format to provider format
        return params

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        # Transform from provider format to OpenAI format
        return response
```

2. Register the adapter in `src/provider_client.py`:

```python
provider_map = {
    # ... existing providers
    "myprovider": MyProviderAdapter,
}
```

3. Export the adapter in `src/adapters/__init__.py`:

```python
from .myprovider import MyProviderAdapter

__all__ = [
    # ... existing exports
    "MyProviderAdapter",
]
```

4. Add tests in `tests/test_adapters.py`:

```python
class TestMyProviderAdapter:
    def test_base_url(self):
        adapter = MyProviderAdapter()
        assert adapter.get_base_url() == "https://api.myprovider.com/v1"

    def test_provider_name(self):
        adapter = MyProviderAdapter()
        assert adapter.get_provider_name() == "myprovider"
```

## Testing

- Write tests for all new features
- Ensure all tests pass before submitting a PR
- Aim for comprehensive test coverage

Run tests with:
```bash
python3 -m pytest tests/ -v
```

## Code Style

- Use type hints for all function parameters and return values
- Follow PEP 8 style guidelines
- Use descriptive variable and function names
- Keep functions focused and single-purpose
- Use docstrings for complex logic only

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Add tests for your changes
4. Ensure all tests pass
5. Update documentation if needed
6. Submit a pull request with a clear description

## Questions?

Feel free to open an issue for questions or discussions about contributing.
