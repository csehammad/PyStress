"""Thread-safe metrics collection for concurrent stress testing."""

import threading
import time
from datetime import datetime
from typing import List
from collections import defaultdict
import statistics

from pystress.models.response import Response
from pystress.metrics.models import Metrics, TimingMetrics, ErrorMetrics


class MetricsCollector:
    """
    Thread-safe metrics collector for aggregating stress test results.

    This collector is designed to work efficiently in a multi-process/multi-threaded
    environment without the GIL bottleneck.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self.metrics = Metrics()
        self._response_times: List[float] = []
        self._dns_times: List[float] = []
        self._connect_times: List[float] = []
        self._tls_times: List[float] = []
        self._ttfb_times: List[float] = []
        self._response_sizes: List[int] = []

        # Time-series tracking
        self._request_timestamps: List[float] = []
        self._window_size = 1.0  # 1 second window for RPS calculation

        self.metrics.start_time = datetime.now()

    def record_response(self, response: Response):
        """Record a response and update metrics."""
        with self._lock:
            self.metrics.total_requests += 1

            if response.success:
                self.metrics.successful_requests += 1
            else:
                self.metrics.failed_requests += 1
                self._record_error(response)

            # Update status code distribution
            self.metrics.status_codes[response.status_code] = \
                self.metrics.status_codes.get(response.status_code, 0) + 1

            # Record timing data
            response_time_ms = response.response_time * 1000
            self._response_times.append(response.response_time)
            self.metrics.add_to_histogram(response_time_ms)

            # Record detailed timings if available
            if response.dns_time > 0:
                self._dns_times.append(response.dns_time)
            if response.connect_time > 0:
                self._connect_times.append(response.connect_time)
            if response.tls_time > 0:
                self._tls_times.append(response.tls_time)
            if response.ttfb > 0:
                self._ttfb_times.append(response.ttfb)

            # Record response size
            if response.size_bytes > 0:
                self._response_sizes.append(response.size_bytes)
                self.metrics.bytes_received += response.size_bytes

            # Time series data
            self._request_timestamps.append(time.time())
            self.metrics.response_time_series.append((response.timestamp, response.response_time))

    def _record_error(self, response: Response):
        """Record error metrics."""
        self.metrics.errors.total_errors += 1

        if response.error:
            error_lower = response.error.lower()

            if "timeout" in error_lower:
                self.metrics.errors.timeout_errors += 1
            elif "connection" in error_lower:
                self.metrics.errors.connection_errors += 1
            elif "http" in error_lower or response.status_code >= 400:
                self.metrics.errors.http_errors += 1
            else:
                self.metrics.errors.unknown_errors += 1

            # Track by error type
            error_type = response.error.split(":")[0] if ":" in response.error else response.error
            self.metrics.errors.errors_by_type[error_type] = \
                self.metrics.errors.errors_by_type.get(error_type, 0) + 1

        # Track by status code
        if response.status_code >= 400:
            self.metrics.errors.errors_by_status_code[response.status_code] = \
                self.metrics.errors.errors_by_status_code.get(response.status_code, 0) + 1

    def update_active_workers(self, count: int):
        """Update the active worker count."""
        with self._lock:
            self.metrics.active_workers = count
            if count > self.metrics.peak_active_workers:
                self.metrics.peak_active_workers = count

    def finalize(self):
        """Calculate final metrics and percentiles."""
        with self._lock:
            self.metrics.end_time = datetime.now()
            self.metrics.elapsed_time = (self.metrics.end_time - self.metrics.start_time).total_seconds()

            # Calculate timing statistics
            if self._response_times:
                self._calculate_timing_stats()

            # Calculate response size statistics
            if self._response_sizes:
                self.metrics.response_size_min = min(self._response_sizes)
                self.metrics.response_size_max = max(self._response_sizes)
                self.metrics.response_size_mean = statistics.mean(self._response_sizes)

            # Calculate derived metrics
            self.metrics.calculate_derived_metrics()

            # Calculate error rate
            if self.metrics.total_requests > 0:
                self.metrics.errors.error_rate = (
                    self.metrics.errors.total_errors / self.metrics.total_requests
                )

    def _calculate_timing_stats(self):
        """Calculate detailed timing statistics."""
        # Main response time statistics
        sorted_times = sorted(self._response_times)
        self.metrics.timing.min = min(sorted_times)
        self.metrics.timing.max = max(sorted_times)
        self.metrics.timing.mean = statistics.mean(sorted_times)
        self.metrics.timing.median = statistics.median(sorted_times)

        # Calculate percentiles
        self.metrics.timing.p50 = self._percentile(sorted_times, 50)
        self.metrics.timing.p75 = self._percentile(sorted_times, 75)
        self.metrics.timing.p90 = self._percentile(sorted_times, 90)
        self.metrics.timing.p95 = self._percentile(sorted_times, 95)
        self.metrics.timing.p99 = self._percentile(sorted_times, 99)
        self.metrics.timing.p999 = self._percentile(sorted_times, 99.9)

        # Standard deviation
        if len(sorted_times) > 1:
            self.metrics.timing.stddev = statistics.stdev(sorted_times)

        # DNS timing statistics
        if self._dns_times:
            self.metrics.timing.dns_min = min(self._dns_times)
            self.metrics.timing.dns_max = max(self._dns_times)
            self.metrics.timing.dns_mean = statistics.mean(self._dns_times)

        # Connect timing statistics
        if self._connect_times:
            self.metrics.timing.connect_min = min(self._connect_times)
            self.metrics.timing.connect_max = max(self._connect_times)
            self.metrics.timing.connect_mean = statistics.mean(self._connect_times)

        # TLS timing statistics
        if self._tls_times:
            self.metrics.timing.tls_min = min(self._tls_times)
            self.metrics.timing.tls_max = max(self._tls_times)
            self.metrics.timing.tls_mean = statistics.mean(self._tls_times)

        # TTFB statistics
        if self._ttfb_times:
            self.metrics.timing.ttfb_min = min(self._ttfb_times)
            self.metrics.timing.ttfb_max = max(self._ttfb_times)
            self.metrics.timing.ttfb_mean = statistics.mean(self._ttfb_times)

    @staticmethod
    def _percentile(sorted_data: List[float], percentile: float) -> float:
        """Calculate percentile from sorted data."""
        if not sorted_data:
            return 0.0

        k = (len(sorted_data) - 1) * (percentile / 100)
        f = int(k)
        c = f + 1

        if c >= len(sorted_data):
            return sorted_data[-1]

        d0 = sorted_data[f]
        d1 = sorted_data[c]
        return d0 + (d1 - d0) * (k - f)

    def get_current_rps(self) -> float:
        """Calculate current requests per second in the last window."""
        with self._lock:
            current_time = time.time()
            cutoff_time = current_time - self._window_size

            # Count requests in the window
            recent_requests = sum(1 for ts in self._request_timestamps if ts >= cutoff_time)
            return recent_requests / self._window_size

    def get_snapshot(self) -> Metrics:
        """Get a snapshot of current metrics without finalizing."""
        with self._lock:
            # Create a copy of current metrics
            snapshot = Metrics()
            snapshot.total_requests = self.metrics.total_requests
            snapshot.successful_requests = self.metrics.successful_requests
            snapshot.failed_requests = self.metrics.failed_requests
            snapshot.status_codes = self.metrics.status_codes.copy()
            snapshot.active_workers = self.metrics.active_workers
            snapshot.start_time = self.metrics.start_time

            # Calculate quick stats
            if self._response_times:
                snapshot.timing.mean = statistics.mean(self._response_times)
                snapshot.timing.min = min(self._response_times)
                snapshot.timing.max = max(self._response_times)

            snapshot.requests_per_second = self.get_current_rps()
            snapshot.calculate_derived_metrics()

            return snapshot
