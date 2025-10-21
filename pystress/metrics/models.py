"""Data models for metrics collection."""

from dataclasses import dataclass, field
from typing import Dict, List
from datetime import datetime


@dataclass
class TimingMetrics:
    """Timing statistics for requests."""

    min: float = float("inf")
    max: float = 0.0
    mean: float = 0.0
    median: float = 0.0
    p50: float = 0.0
    p75: float = 0.0
    p90: float = 0.0
    p95: float = 0.0
    p99: float = 0.0
    p999: float = 0.0
    stddev: float = 0.0

    # Additional timing breakdowns
    dns_min: float = 0.0
    dns_max: float = 0.0
    dns_mean: float = 0.0
    connect_min: float = 0.0
    connect_max: float = 0.0
    connect_mean: float = 0.0
    tls_min: float = 0.0
    tls_max: float = 0.0
    tls_mean: float = 0.0
    ttfb_min: float = 0.0
    ttfb_max: float = 0.0
    ttfb_mean: float = 0.0


@dataclass
class ErrorMetrics:
    """Error tracking metrics."""

    total_errors: int = 0
    timeout_errors: int = 0
    connection_errors: int = 0
    http_errors: int = 0
    unknown_errors: int = 0

    # Error types by category
    errors_by_type: Dict[str, int] = field(default_factory=dict)
    errors_by_status_code: Dict[int, int] = field(default_factory=dict)

    # Error rate over time
    error_rate: float = 0.0
    error_rate_history: List[float] = field(default_factory=list)


@dataclass
class Metrics:
    """Comprehensive metrics for a stress test run."""

    # Basic counters
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0

    # Timing metrics
    timing: TimingMetrics = field(default_factory=TimingMetrics)

    # Error metrics
    errors: ErrorMetrics = field(default_factory=ErrorMetrics)

    # Throughput metrics
    requests_per_second: float = 0.0
    requests_per_second_history: List[tuple] = field(default_factory=list)  # [(timestamp, rps), ...]
    bytes_sent: int = 0
    bytes_received: int = 0
    bytes_per_second: float = 0.0

    # Status code distribution
    status_codes: Dict[int, int] = field(default_factory=dict)

    # Response size statistics
    response_size_min: int = 0
    response_size_max: int = 0
    response_size_mean: float = 0.0

    # Concurrency metrics
    active_workers: int = 0
    peak_active_workers: int = 0
    avg_active_workers: float = 0.0

    # Time tracking
    start_time: datetime = None
    end_time: datetime = None
    elapsed_time: float = 0.0

    # Resource utilization (if available)
    cpu_usage_percent: float = 0.0
    memory_usage_mb: float = 0.0
    peak_memory_mb: float = 0.0

    # Additional statistics
    success_rate: float = 0.0
    error_rate: float = 0.0

    # Latency distribution buckets (histogram)
    latency_buckets: Dict[str, int] = field(default_factory=lambda: {
        "0-10ms": 0,
        "10-50ms": 0,
        "50-100ms": 0,
        "100-250ms": 0,
        "250-500ms": 0,
        "500-1000ms": 0,
        "1000-5000ms": 0,
        "5000+ms": 0,
    })

    # Time series data for graphing
    response_time_series: List[tuple] = field(default_factory=list)  # [(timestamp, response_time), ...]

    def calculate_derived_metrics(self):
        """Calculate derived metrics from raw counters."""
        if self.total_requests > 0:
            self.success_rate = self.successful_requests / self.total_requests
            self.error_rate = self.failed_requests / self.total_requests

        if self.elapsed_time > 0:
            self.requests_per_second = self.total_requests / self.elapsed_time
            self.bytes_per_second = (self.bytes_sent + self.bytes_received) / self.elapsed_time

    def add_to_histogram(self, response_time_ms: float):
        """Add a response time to the latency histogram."""
        if response_time_ms < 10:
            self.latency_buckets["0-10ms"] += 1
        elif response_time_ms < 50:
            self.latency_buckets["10-50ms"] += 1
        elif response_time_ms < 100:
            self.latency_buckets["50-100ms"] += 1
        elif response_time_ms < 250:
            self.latency_buckets["100-250ms"] += 1
        elif response_time_ms < 500:
            self.latency_buckets["250-500ms"] += 1
        elif response_time_ms < 1000:
            self.latency_buckets["500-1000ms"] += 1
        elif response_time_ms < 5000:
            self.latency_buckets["1000-5000ms"] += 1
        else:
            self.latency_buckets["5000+ms"] += 1
