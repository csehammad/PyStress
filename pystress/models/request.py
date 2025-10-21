"""Request model for HTTP requests."""

from dataclasses import dataclass, field
from typing import Dict, Optional, Any


@dataclass
class Request:
    """Represents an HTTP request to be executed during stress testing."""

    url: str
    method: str = "GET"
    headers: Dict[str, str] = field(default_factory=dict)
    body: Optional[Any] = None
    timeout: float = 30.0

    def __post_init__(self):
        """Validate request parameters."""
        self.method = self.method.upper()
        if self.method not in ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]:
            raise ValueError(f"Invalid HTTP method: {self.method}")
