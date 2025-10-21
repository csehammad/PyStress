"""JSON reporter for exporting stress test results."""

import json
from datetime import datetime
from pathlib import Path

from pystress.metrics.models import Metrics


class JSONReporter:
    """Exports stress test results to JSON format."""

    @staticmethod
    def to_dict(metrics: Metrics) -> dict:
        """Convert metrics to a dictionary."""
        return {
            "summary": {
                "total_requests": metrics.total_requests,
                "successful_requests": metrics.successful_requests,
                "failed_requests": metrics.failed_requests,
                "success_rate": metrics.success_rate,
                "error_rate": metrics.error_rate,
                "elapsed_time_seconds": metrics.elapsed_time,
                "start_time": metrics.start_time.isoformat() if metrics.start_time else None,
                "end_time": metrics.end_time.isoformat() if metrics.end_time else None,
            },
            "timing": {
                "min_seconds": metrics.timing.min,
                "max_seconds": metrics.timing.max,
                "mean_seconds": metrics.timing.mean,
                "median_seconds": metrics.timing.median,
                "stddev_seconds": metrics.timing.stddev,
                "percentiles": {
                    "p50": metrics.timing.p50,
                    "p75": metrics.timing.p75,
                    "p90": metrics.timing.p90,
                    "p95": metrics.timing.p95,
                    "p99": metrics.timing.p99,
                    "p999": metrics.timing.p999,
                },
                "detailed_breakdown": {
                    "dns": {
                        "min": metrics.timing.dns_min,
                        "max": metrics.timing.dns_max,
                        "mean": metrics.timing.dns_mean,
                    },
                    "connect": {
                        "min": metrics.timing.connect_min,
                        "max": metrics.timing.connect_max,
                        "mean": metrics.timing.connect_mean,
                    },
                    "tls": {
                        "min": metrics.timing.tls_min,
                        "max": metrics.timing.tls_max,
                        "mean": metrics.timing.tls_mean,
                    },
                    "ttfb": {
                        "min": metrics.timing.ttfb_min,
                        "max": metrics.timing.ttfb_max,
                        "mean": metrics.timing.ttfb_mean,
                    },
                },
            },
            "throughput": {
                "requests_per_second": metrics.requests_per_second,
                "bytes_sent": metrics.bytes_sent,
                "bytes_received": metrics.bytes_received,
                "bytes_per_second": metrics.bytes_per_second,
            },
            "status_codes": dict(metrics.status_codes),
            "errors": {
                "total_errors": metrics.errors.total_errors,
                "error_rate": metrics.errors.error_rate,
                "timeout_errors": metrics.errors.timeout_errors,
                "connection_errors": metrics.errors.connection_errors,
                "http_errors": metrics.errors.http_errors,
                "unknown_errors": metrics.errors.unknown_errors,
                "errors_by_type": dict(metrics.errors.errors_by_type),
                "errors_by_status_code": {
                    str(k): v for k, v in metrics.errors.errors_by_status_code.items()
                },
            },
            "latency_histogram": dict(metrics.latency_buckets),
            "response_size": {
                "min_bytes": metrics.response_size_min,
                "max_bytes": metrics.response_size_max,
                "mean_bytes": metrics.response_size_mean,
            },
            "concurrency": {
                "peak_active_workers": metrics.peak_active_workers,
                "avg_active_workers": metrics.avg_active_workers,
            },
            "resources": {
                "cpu_usage_percent": metrics.cpu_usage_percent,
                "memory_usage_mb": metrics.memory_usage_mb,
                "peak_memory_mb": metrics.peak_memory_mb,
            },
        }

    def export_json(self, metrics: Metrics, output_path: str = "stress_test_results.json"):
        """Export metrics to a JSON file."""
        data = self.to_dict(metrics)

        output_file = Path(output_path)
        with output_file.open("w") as f:
            json.dump(data, f, indent=2)

        print(f"Results exported to: {output_file.absolute()}")

    def print_json(self, metrics: Metrics):
        """Print metrics as formatted JSON to console."""
        data = self.to_dict(metrics)
        print(json.dumps(data, indent=2))
