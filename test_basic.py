"""Quick test to verify PyStress implementation."""

import sys
sys.path.insert(0, '/home/user/PyStress')

from pystress import Plan, RequestConfig, execute_plan
from pystress.reporters.console import ConsoleReporter
from pystress.reporters.json_reporter import JSONReporter


def test_plan_creation():
    """Test that we can create a plan."""
    print("Testing plan creation...")

    request_config = RequestConfig(
        url="https://httpbin.org/get",
        method="GET",
        timeout=10.0,
    )

    plan = Plan(
        name="Test Plan",
        request_config=request_config,
        num_workers=2,
        requests_per_worker=5,
    )

    assert plan.name == "Test Plan"
    assert plan.num_workers == 2
    assert plan.total_requests() == 10
    print("✓ Plan creation successful")


def test_metrics_collection():
    """Test metrics collection."""
    print("\nTesting metrics collection...")

    from pystress.metrics.collector import MetricsCollector
    from pystress.models.response import Response
    from datetime import datetime

    collector = MetricsCollector()

    # Add some test responses
    for i in range(10):
        response = Response(
            status_code=200,
            response_time=0.1 + (i * 0.01),
            timestamp=datetime.now(),
            success=True,
            size_bytes=1024,
        )
        collector.record_response(response)

    collector.finalize()

    assert collector.metrics.total_requests == 10
    assert collector.metrics.successful_requests == 10
    assert collector.metrics.failed_requests == 0
    print("✓ Metrics collection successful")


def test_reporters():
    """Test reporters."""
    print("\nTesting reporters...")

    from pystress.metrics.models import Metrics, TimingMetrics
    from datetime import datetime

    metrics = Metrics()
    metrics.total_requests = 100
    metrics.successful_requests = 95
    metrics.failed_requests = 5
    metrics.start_time = datetime.now()
    metrics.end_time = datetime.now()
    metrics.elapsed_time = 10.5
    metrics.timing.mean = 0.15
    metrics.timing.p95 = 0.25
    metrics.timing.p99 = 0.35
    metrics.calculate_derived_metrics()

    # Test console reporter
    reporter = ConsoleReporter()
    print("\n--- Console Reporter Output ---")
    reporter.print_report(metrics)

    # Test JSON reporter
    json_reporter = JSONReporter()
    data = json_reporter.to_dict(metrics)
    assert "summary" in data
    assert "timing" in data
    assert data["summary"]["total_requests"] == 100

    print("\n✓ Reporters working correctly")


def test_full_integration():
    """Test full integration with a real (small) request."""
    print("\n\nTesting full integration with httpbin...")

    request_config = RequestConfig(
        url="https://httpbin.org/get",
        method="GET",
        headers={"User-Agent": "PyStress-Test"},
        timeout=10.0,
    )

    plan = Plan(
        name="Integration Test",
        request_config=request_config,
        num_workers=2,
        requests_per_worker=3,  # Only 6 requests total
        verbose=False,
    )

    print(f"Running {plan.total_requests()} requests with {plan.num_workers} workers...")

    try:
        collector = execute_plan(plan, use_processes=False)  # Use threads for simplicity

        print(f"\n✓ Integration test completed!")
        print(f"  Total requests: {collector.metrics.total_requests}")
        print(f"  Successful: {collector.metrics.successful_requests}")
        print(f"  Failed: {collector.metrics.failed_requests}")
        print(f"  Success rate: {collector.metrics.success_rate * 100:.2f}%")
        print(f"  Average RPS: {collector.metrics.requests_per_second:.2f}")

        # Display full report
        print("\n--- Full Report ---")
        reporter = ConsoleReporter()
        reporter.print_report(collector.metrics)

        return collector.metrics.total_requests > 0

    except Exception as e:
        print(f"✗ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 80)
    print(" " * 25 + "PYSTRESS TESTS")
    print("=" * 80)

    try:
        test_plan_creation()
        test_metrics_collection()
        test_reporters()

        # Run integration test
        success = test_full_integration()

        print("\n" + "=" * 80)
        if success:
            print(" " * 20 + "✓ ALL TESTS PASSED!")
        else:
            print(" " * 20 + "✗ SOME TESTS FAILED")
        print("=" * 80)

    except Exception as e:
        print(f"\n✗ Tests failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
