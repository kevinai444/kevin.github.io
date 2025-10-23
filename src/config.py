from dataclasses import dataclass, field
from typing import Optional, Dict, Any


@dataclass
class RetryConfig:
    max_retries: int = 3
    initial_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True


@dataclass
class ClientConfig:
    api_key: str
    base_url: str
    model: str
    timeout: float = 60.0
    retry_config: RetryConfig = field(default_factory=RetryConfig)
    headers: Optional[Dict[str, str]] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None
    extra_params: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        if self.headers is None:
            self.headers = {}
        if self.extra_params is None:
            self.extra_params = {}
