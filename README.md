# PyStress

A powerful Python library for stress-testing REST APIs using true parallelism (no GIL). PyStress provides comprehensive performance metrics, flexible load patterns, and detailed statistical analysis for your API testing needs.

## Features

### Comprehensive Statistics

PyStress tracks and reports extensive metrics for your stress tests:

**Response Time Metrics:**
- Min, Max, Mean, Median, Standard Deviation
- Percentiles: p50, p75, p90, p95, p99, p99.9
- Detailed timing breakdown: DNS, Connection, TLS, Time to First Byte (TTFB)
- Latency distribution histogram

**Throughput Metrics:**
- Requests per second (RPS)
- Bytes sent and received
- Bandwidth utilization
- RPS history over time

**Error Analysis:**
- Total error count and error rate
- Error categorization (timeout, connection, HTTP, unknown)
- Error breakdown by type and status code
- Success rate tracking

**Resource Metrics:**
- Active worker tracking
- Peak concurrency
- Response size statistics
- Status code distribution

### True Parallelism

PyStress uses Python's `ProcessPoolExecutor` to achieve true parallelism, bypassing the Global Interpreter Lock (GIL) for maximum performance and accurate load generation.

### Flexible Load Patterns

- **Constant Load**: Maintain steady request rate
- **Ramp-Up**: Gradually increase load over time
- **Spike**: Sudden load spikes
- **Wave**: Oscillating load pattern
- **Step**: Step-wise load increases

### Advanced Configuration

- Rate limiting and throttling
- Retry logic with configurable delays
- Connection pooling and keep-alive
- Custom headers, authentication, and request bodies
- Success criteria validation
- Real-time progress reporting

## Installation

```bash
pip install pystress
```

Or install from source:

```bash
git clone https://github.com/yourusername/PyStress.git
cd PyStress
pip install -e .
```

## Quick Start

### Basic Example

```python
from pystress import Plan, RequestConfig, execute_plan
from pystress.reporters.console import ConsoleReporter

# Configure the request
request_config = RequestConfig(
    url="https://api.example.com/endpoint",
    method="GET",
    headers={"Authorization": "Bearer token123"},
    timeout=10.0,
)

# Create a stress test plan
plan = Plan(
    name="API Load Test",
    request_config=request_config,
    num_workers=10,
    requests_per_worker=100,  # 1000 total requests
    verbose=True,
)

# Execute and get results
collector = execute_plan(plan, use_processes=True)

# Display comprehensive statistics
reporter = ConsoleReporter()
reporter.print_report(collector.metrics)
```

### Advanced Example with Full Statistics

```python
from pystress import Plan, RequestConfig, execute_plan
from pystress.core.plan import LoadPattern
from pystress.reporters.console import ConsoleReporter
from pystress.reporters.json_reporter import JSONReporter

# Configure request with authentication
request_config = RequestConfig(
    url="https://api.example.com/data",
    method="POST",
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer token123",
    },
    body='{"data": "test"}',
    timeout=15.0,
)

# Create comprehensive plan
plan = Plan(
    name="Production Load Test",
    request_config=request_config,

    # Concurrency
    num_workers=20,
    duration_seconds=60,  # Run for 60 seconds

    # Load pattern with gradual ramp-up
    load_pattern=LoadPattern.RAMP_UP,
    ramp_up_seconds=10,
    ramp_down_seconds=5,

    # Rate limiting
    requests_per_second=100,

    # Retry logic
    max_retries=2,
    retry_delay=0.5,
    retry_on_status=[500, 502, 503, 504],

    # Success criteria
    expected_status_codes=[200, 201],
    max_error_rate=0.05,  # 5% max
    max_p95_latency=2.0,  # 2 seconds
    max_p99_latency=5.0,  # 5 seconds

    # Detailed metrics
    collect_detailed_metrics=True,
    track_individual_timings=True,

    # Progress reporting
    verbose=True,
    report_interval=5.0,

    # Metadata
    tags={"env": "prod", "version": "v2.0"},
)

# Execute stress test
collector = execute_plan(plan, use_processes=True)

# Display results
ConsoleReporter().print_report(collector.metrics)

# Export to JSON for further analysis
JSONReporter().export_json(collector.metrics, "test_results.json")
```

## Sample Output

When you run a stress test, PyStress provides comprehensive statistics:

```
================================================================================
                         STRESS TEST RESULTS
================================================================================

📊 OVERVIEW
--------------------------------------------------------------------------------
  Total Requests:        1,000
  Successful:            987 (98.70%)
  Failed:                13 (1.30%)
  Duration:              12.45s
  Peak Workers:          10

⏱️  RESPONSE TIME STATISTICS
--------------------------------------------------------------------------------
  Minimum:               45.23ms
  Maximum:               892.15ms
  Mean:                  156.78ms
  Median:                142.33ms
  Std Deviation:         67.89ms

  50th Percentile (p50): 142.33ms
  75th Percentile (p75): 189.45ms
  90th Percentile (p90): 245.67ms
  95th Percentile (p95): 298.12ms
  99th Percentile (p99): 456.78ms
  99.9th Percentile:     789.34ms

🔍 DETAILED TIMING BREAKDOWN
--------------------------------------------------------------------------------
  DNS Resolution:
    Min:  2.34ms
    Max:  15.67ms
    Mean: 5.12ms
  Connection:
    Min:  8.45ms
    Max:  34.56ms
    Mean: 12.34ms
  TLS Handshake:
    Min:  15.67ms
    Max:  56.78ms
    Mean: 23.45ms
  Time to First Byte:
    Min:  25.34ms
    Max:  345.67ms
    Mean: 89.12ms

🚀 THROUGHPUT
--------------------------------------------------------------------------------
  Requests/sec:          80.32
  Data Sent:             125.45KB
  Data Received:         2.34MB
  Bandwidth:             192.45KB/s

📈 STATUS CODE DISTRIBUTION
--------------------------------------------------------------------------------
  200:    987 (98.70%) ████████████████████████████████████████████████
  500:      8 ( 0.80%)
  503:      5 ( 0.50%)

📊 LATENCY DISTRIBUTION
--------------------------------------------------------------------------------
  0-10ms              0 ( 0.00%)
  10-50ms            45 ( 4.50%) ████
  50-100ms          234 (23.40%) ███████████████████
  100-250ms         567 (56.70%) ██████████████████████████████████████████████
  250-500ms         134 (13.40%) ███████████
  500-1000ms         20 ( 2.00%) █
  1000-5000ms         0 ( 0.00%)
  5000+ms             0 ( 0.00%)

📦 RESPONSE SIZE STATISTICS
--------------------------------------------------------------------------------
  Minimum:               1.23KB
  Maximum:               5.67KB
  Mean:                  2.34KB
================================================================================
```

## Statistics Tracked

PyStress provides over 50+ different metrics and statistics:

### Timing Statistics
- Response time: min, max, mean, median, stddev
- Percentiles: p50, p75, p90, p95, p99, p99.9
- DNS resolution time
- Connection establishment time
- TLS handshake time
- Time to first byte (TTFB)
- Download time

### Throughput Statistics
- Total requests executed
- Requests per second (current and average)
- Data sent (bytes)
- Data received (bytes)
- Bandwidth utilization
- RPS history over time

### Success & Error Metrics
- Success count and rate
- Failure count and rate
- Error categorization:
  - Timeout errors
  - Connection errors
  - HTTP errors
  - Unknown errors
- Error breakdown by type
- Error breakdown by status code

### Distribution Metrics
- Status code distribution
- Latency histogram (8 buckets)
- Response size: min, max, mean

### Concurrency Metrics
- Active workers
- Peak active workers
- Average active workers

### Resource Metrics
- CPU usage percentage
- Memory usage
- Peak memory usage

## Export Formats

PyStress supports multiple export formats for integration with analysis tools:

### Console Output
Rich, colored terminal output with charts and tables.

### JSON Export
Complete metrics export in JSON format for programmatic analysis.

### CSV Export (Coming Soon)
Tabular data export for spreadsheet analysis.

### HTML Report (Coming Soon)
Interactive HTML reports with charts and graphs.

## Configuration Options

### Plan Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Test plan name |
| `request_config` | RequestConfig | Request configuration |
| `num_workers` | int | Number of parallel workers |
| `requests_per_worker` | int | Requests per worker (optional) |
| `duration_seconds` | float | Test duration (optional) |
| `requests_per_second` | float | Target RPS (rate limiting) |
| `load_pattern` | LoadPattern | Load pattern type |
| `ramp_up_seconds` | float | Ramp-up time |
| `ramp_down_seconds` | float | Ramp-down time |
| `max_retries` | int | Max retry attempts |
| `retry_delay` | float | Delay between retries |
| `max_error_rate` | float | Maximum acceptable error rate |
| `max_p95_latency` | float | Maximum p95 latency |
| `max_p99_latency` | float | Maximum p99 latency |
| `verbose` | bool | Enable verbose output |

### Request Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | str | Target URL |
| `method` | str | HTTP method |
| `headers` | dict | HTTP headers |
| `body` | Any | Request body |
| `timeout` | float | Request timeout |
| `verify_ssl` | bool | Verify SSL certificates |
| `follow_redirects` | bool | Follow HTTP redirects |
| `auth` | tuple | Basic auth (username, password) |
| `bearer_token` | str | Bearer token authentication |
| `params` | dict | Query parameters |
| `cookies` | dict | HTTP cookies |

## Use Cases

- **Performance Testing**: Measure API performance under load
- **Capacity Planning**: Determine maximum request capacity
- **Regression Testing**: Detect performance regressions
- **SLA Validation**: Verify SLA compliance
- **Stress Testing**: Find breaking points
- **Load Testing**: Simulate realistic user load
- **Spike Testing**: Test behavior under sudden load spikes

## Requirements

- Python 3.9+
- httpx (for advanced HTTP features)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

Apache License 2.0

## Roadmap

- [ ] WebSocket support
- [ ] HTML report generation
- [ ] CSV export
- [ ] Real-time dashboard
- [ ] Distributed testing across multiple machines
- [ ] CI/CD integration examples
- [ ] Prometheus metrics export
- [ ] Custom load pattern scripting
- [ ] Request chaining and dependencies
- [ ] Authentication helpers (OAuth, API keys, etc.)
