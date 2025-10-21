"""Plan definition for stress testing scenarios."""

from dataclasses import dataclass, field
from typing import Dict, Optional, List, Any, Literal
from enum import Enum


class LoadPattern(Enum):
    """Load pattern types for stress testing."""

    CONSTANT = "constant"  # Maintain constant load
    RAMP_UP = "ramp_up"  # Gradually increase load
    SPIKE = "spike"  # Sudden spike in load
    WAVE = "wave"  # Wave pattern (up and down)
    STEP = "step"  # Step increases


@dataclass
class RequestConfig:
    """Configuration for HTTP requests."""

    url: str
    method: str = "GET"
    headers: Dict[str, str] = field(default_factory=dict)
    body: Optional[Any] = None
    timeout: float = 30.0
    follow_redirects: bool = True
    verify_ssl: bool = True

    # Authentication
    auth: Optional[tuple] = None  # (username, password) for basic auth
    bearer_token: Optional[str] = None

    # Request parameters
    params: Dict[str, str] = field(default_factory=dict)
    cookies: Dict[str, str] = field(default_factory=dict)


@dataclass
class Plan:
    """
    Comprehensive stress testing plan with extensive configuration options.

    This class defines all parameters for a stress test, including:
    - Request configuration
    - Load patterns and concurrency
    - Duration and iteration settings
    - Throttling and rate limiting
    - Success criteria and thresholds
    """

    name: str
    request_config: RequestConfig

    # Concurrency settings
    num_workers: int = 10  # Number of parallel workers (processes/threads)
    requests_per_worker: Optional[int] = None  # Total requests per worker

    # Duration settings (mutually exclusive with requests_per_worker)
    duration_seconds: Optional[float] = None  # Total test duration
    requests_per_second: Optional[float] = None  # Target RPS (rate limiting)

    # Load pattern
    load_pattern: LoadPattern = LoadPattern.CONSTANT
    ramp_up_seconds: float = 0  # Time to ramp up to full load
    ramp_down_seconds: float = 0  # Time to ramp down

    # Advanced load pattern settings
    spike_intervals: Optional[List[tuple]] = None  # [(start_sec, end_sec, multiplier), ...]
    wave_period: float = 60.0  # Period for wave pattern in seconds
    step_duration: float = 10.0  # Duration of each step in step pattern
    step_increment: int = 5  # Worker increment per step

    # Throttling and delays
    delay_between_requests: float = 0.0  # Delay between requests (per worker)
    random_delay: bool = False  # Add random jitter to delays
    max_random_delay: float = 1.0  # Max random delay if enabled

    # Retry settings
    max_retries: int = 0  # Number of retries for failed requests
    retry_delay: float = 1.0  # Delay between retries
    retry_on_status: List[int] = field(default_factory=lambda: [500, 502, 503, 504])

    # Success criteria
    expected_status_codes: List[int] = field(default_factory=lambda: [200, 201, 204])
    max_error_rate: float = 0.05  # Maximum acceptable error rate (5%)
    max_p95_latency: Optional[float] = None  # Maximum acceptable p95 latency
    max_p99_latency: Optional[float] = None  # Maximum acceptable p99 latency

    # Keep-alive and connection pooling
    connection_pool_size: int = 100
    keep_alive: bool = True

    # Metrics collection settings
    collect_detailed_metrics: bool = True  # Collect per-request metrics
    metrics_interval: float = 1.0  # Interval for metrics aggregation
    track_individual_timings: bool = True  # Track DNS, connect, TLS, etc.

    # Output settings
    verbose: bool = False
    report_interval: float = 5.0  # How often to print progress reports

    # Tags and metadata
    tags: Dict[str, str] = field(default_factory=dict)
    description: str = ""

    def __post_init__(self):
        """Validate plan configuration."""
        if self.requests_per_worker is None and self.duration_seconds is None:
            raise ValueError("Either requests_per_worker or duration_seconds must be specified")

        if self.requests_per_worker is not None and self.duration_seconds is not None:
            raise ValueError("Cannot specify both requests_per_worker and duration_seconds")

        if self.num_workers <= 0:
            raise ValueError("num_workers must be positive")

        if self.ramp_up_seconds < 0 or self.ramp_down_seconds < 0:
            raise ValueError("Ramp times cannot be negative")

    def total_requests(self) -> Optional[int]:
        """Calculate total requests if deterministic."""
        if self.requests_per_worker:
            return self.num_workers * self.requests_per_worker
        return None

    def estimated_duration(self) -> Optional[float]:
        """Estimate test duration in seconds."""
        if self.duration_seconds:
            return self.duration_seconds + self.ramp_up_seconds + self.ramp_down_seconds

        if self.requests_per_worker and self.requests_per_second:
            base_duration = (self.num_workers * self.requests_per_worker) / self.requests_per_second
            return base_duration + self.ramp_up_seconds + self.ramp_down_seconds

        return None
