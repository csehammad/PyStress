"""Response model for HTTP responses."""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class Response:
    """Represents an HTTP response from a stress test request."""

    status_code: int
    response_time: float  # in seconds
    timestamp: datetime
    success: bool
    error: Optional[str] = None
    size_bytes: int = 0
    headers: Dict[str, str] = None
    body: Optional[Any] = None

    # Detailed timing breakdowns
    dns_time: float = 0.0
    connect_time: float = 0.0
    tls_time: float = 0.0
    ttfb: float = 0.0  # Time to first byte
    download_time: float = 0.0

    def __post_init__(self):
        """Initialize default values."""
        if self.headers is None:
            self.headers = {}
