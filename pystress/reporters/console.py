"""Console reporter for displaying stress test results in terminal."""

from pystress.metrics.models import Metrics


class ConsoleReporter:
    """Formats and displays comprehensive stress test results to console."""

    @staticmethod
    def format_time(seconds: float) -> str:
        """Format time in a human-readable way."""
        if seconds < 0.001:
            return f"{seconds * 1000000:.0f}µs"
        elif seconds < 1:
            return f"{seconds * 1000:.2f}ms"
        else:
            return f"{seconds:.2f}s"

    @staticmethod
    def format_bytes(bytes_count: int) -> str:
        """Format bytes in a human-readable way."""
        for unit in ["B", "KB", "MB", "GB"]:
            if bytes_count < 1024:
                return f"{bytes_count:.2f}{unit}"
            bytes_count /= 1024
        return f"{bytes_count:.2f}TB"

    def print_report(self, metrics: Metrics):
        """Print a comprehensive report to console."""
        print("\n" + "=" * 80)
        print(" " * 25 + "STRESS TEST RESULTS")
        print("=" * 80)

        # Overview section
        self._print_overview(metrics)

        # Timing statistics
        self._print_timing_stats(metrics)

        # Detailed timing breakdown
        self._print_detailed_timings(metrics)

        # Throughput statistics
        self._print_throughput_stats(metrics)

        # Status code distribution
        self._print_status_codes(metrics)

        # Error analysis
        self._print_error_analysis(metrics)

        # Latency histogram
        self._print_latency_histogram(metrics)

        # Response size statistics
        self._print_response_size_stats(metrics)

        print("=" * 80)

    def _print_overview(self, metrics: Metrics):
        """Print overview section."""
        print("\n📊 OVERVIEW")
        print("-" * 80)
        print(f"  Total Requests:        {metrics.total_requests:,}")
        print(f"  Successful:            {metrics.successful_requests:,} ({metrics.success_rate * 100:.2f}%)")
        print(f"  Failed:                {metrics.failed_requests:,} ({metrics.error_rate * 100:.2f}%)")
        print(f"  Duration:              {self.format_time(metrics.elapsed_time)}")
        print(f"  Peak Workers:          {metrics.peak_active_workers}")

    def _print_timing_stats(self, metrics: Metrics):
        """Print timing statistics section."""
        t = metrics.timing
        print("\n⏱️  RESPONSE TIME STATISTICS")
        print("-" * 80)
        print(f"  Minimum:               {self.format_time(t.min)}")
        print(f"  Maximum:               {self.format_time(t.max)}")
        print(f"  Mean:                  {self.format_time(t.mean)}")
        print(f"  Median:                {self.format_time(t.median)}")
        print(f"  Std Deviation:         {self.format_time(t.stddev)}")
        print()
        print(f"  50th Percentile (p50): {self.format_time(t.p50)}")
        print(f"  75th Percentile (p75): {self.format_time(t.p75)}")
        print(f"  90th Percentile (p90): {self.format_time(t.p90)}")
        print(f"  95th Percentile (p95): {self.format_time(t.p95)}")
        print(f"  99th Percentile (p99): {self.format_time(t.p99)}")
        print(f"  99.9th Percentile:     {self.format_time(t.p999)}")

    def _print_detailed_timings(self, metrics: Metrics):
        """Print detailed timing breakdown."""
        t = metrics.timing
        if t.dns_mean > 0 or t.connect_mean > 0:
            print("\n🔍 DETAILED TIMING BREAKDOWN")
            print("-" * 80)

            if t.dns_mean > 0:
                print(f"  DNS Resolution:")
                print(f"    Min:  {self.format_time(t.dns_min)}")
                print(f"    Max:  {self.format_time(t.dns_max)}")
                print(f"    Mean: {self.format_time(t.dns_mean)}")

            if t.connect_mean > 0:
                print(f"  Connection:")
                print(f"    Min:  {self.format_time(t.connect_min)}")
                print(f"    Max:  {self.format_time(t.connect_max)}")
                print(f"    Mean: {self.format_time(t.connect_mean)}")

            if t.tls_mean > 0:
                print(f"  TLS Handshake:")
                print(f"    Min:  {self.format_time(t.tls_min)}")
                print(f"    Max:  {self.format_time(t.tls_max)}")
                print(f"    Mean: {self.format_time(t.tls_mean)}")

            if t.ttfb_mean > 0:
                print(f"  Time to First Byte:")
                print(f"    Min:  {self.format_time(t.ttfb_min)}")
                print(f"    Max:  {self.format_time(t.ttfb_max)}")
                print(f"    Mean: {self.format_time(t.ttfb_mean)}")

    def _print_throughput_stats(self, metrics: Metrics):
        """Print throughput statistics."""
        print("\n🚀 THROUGHPUT")
        print("-" * 80)
        print(f"  Requests/sec:          {metrics.requests_per_second:.2f}")
        print(f"  Data Sent:             {self.format_bytes(metrics.bytes_sent)}")
        print(f"  Data Received:         {self.format_bytes(metrics.bytes_received)}")
        print(f"  Bandwidth:             {self.format_bytes(int(metrics.bytes_per_second))}/s")

    def _print_status_codes(self, metrics: Metrics):
        """Print status code distribution."""
        if metrics.status_codes:
            print("\n📈 STATUS CODE DISTRIBUTION")
            print("-" * 80)
            sorted_codes = sorted(metrics.status_codes.items())
            for code, count in sorted_codes:
                percentage = (count / metrics.total_requests) * 100
                bar_length = int(percentage / 2)
                bar = "█" * bar_length
                print(f"  {code}: {count:6,} ({percentage:5.2f}%) {bar}")

    def _print_error_analysis(self, metrics: Metrics):
        """Print error analysis."""
        if metrics.errors.total_errors > 0:
            print("\n❌ ERROR ANALYSIS")
            print("-" * 80)
            print(f"  Total Errors:          {metrics.errors.total_errors:,}")
            print(f"  Error Rate:            {metrics.errors.error_rate * 100:.2f}%")
            print(f"  Timeout Errors:        {metrics.errors.timeout_errors:,}")
            print(f"  Connection Errors:     {metrics.errors.connection_errors:,}")
            print(f"  HTTP Errors:           {metrics.errors.http_errors:,}")
            print(f"  Unknown Errors:        {metrics.errors.unknown_errors:,}")

            if metrics.errors.errors_by_type:
                print("\n  Error Types:")
                for error_type, count in sorted(
                    metrics.errors.errors_by_type.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:5]:  # Top 5
                    print(f"    {error_type}: {count:,}")

            if metrics.errors.errors_by_status_code:
                print("\n  Error Status Codes:")
                for code, count in sorted(metrics.errors.errors_by_status_code.items()):
                    print(f"    {code}: {count:,}")

    def _print_latency_histogram(self, metrics: Metrics):
        """Print latency distribution histogram."""
        print("\n📊 LATENCY DISTRIBUTION")
        print("-" * 80)

        max_count = max(metrics.latency_buckets.values()) if metrics.latency_buckets else 1

        for bucket, count in metrics.latency_buckets.items():
            if count > 0:
                percentage = (count / metrics.total_requests) * 100
                bar_length = int((count / max_count) * 40)
                bar = "█" * bar_length
                print(f"  {bucket:15} {count:6,} ({percentage:5.2f}%) {bar}")

    def _print_response_size_stats(self, metrics: Metrics):
        """Print response size statistics."""
        if metrics.response_size_mean > 0:
            print("\n📦 RESPONSE SIZE STATISTICS")
            print("-" * 80)
            print(f"  Minimum:               {self.format_bytes(metrics.response_size_min)}")
            print(f"  Maximum:               {self.format_bytes(metrics.response_size_max)}")
            print(f"  Mean:                  {self.format_bytes(int(metrics.response_size_mean))}")
