"""Advanced example showcasing all PyStress features."""

from pystress import Plan, RequestConfig, execute_plan
from pystress.core.plan import LoadPattern
from pystress.reporters.console import ConsoleReporter
from pystress.reporters.json_reporter import JSONReporter


def main():
    """Run an advanced stress test with all features."""

    # Create a comprehensive request configuration
    request_config = RequestConfig(
        url="https://httpbin.org/post",
        method="POST",
        headers={
            "User-Agent": "PyStress/0.1.0",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        body='{"test": "data", "timestamp": "2024"}',
        timeout=15.0,
        follow_redirects=True,
        verify_ssl=True,
    )

    # Create an advanced stress test plan with comprehensive settings
    plan = Plan(
        name="Advanced API Stress Test with Full Statistics",
        request_config=request_config,
        description="Comprehensive stress test demonstrating all features",

        # Concurrency settings
        num_workers=10,
        duration_seconds=30,  # Run for 30 seconds

        # Load pattern with ramp-up
        load_pattern=LoadPattern.RAMP_UP,
        ramp_up_seconds=5,  # Gradually increase load over 5 seconds
        ramp_down_seconds=3,  # Gradually decrease over 3 seconds

        # Rate limiting
        requests_per_second=50,  # Target 50 RPS total

        # Retry settings
        max_retries=2,
        retry_delay=0.5,
        retry_on_status=[500, 502, 503, 504],

        # Success criteria
        expected_status_codes=[200, 201, 202],
        max_error_rate=0.05,  # 5% max error rate
        max_p95_latency=2.0,  # 2 seconds max for p95
        max_p99_latency=5.0,  # 5 seconds max for p99

        # Metrics collection
        collect_detailed_metrics=True,
        track_individual_timings=True,
        metrics_interval=1.0,

        # Output settings
        verbose=True,
        report_interval=5.0,

        # Metadata
        tags={
            "environment": "production",
            "version": "1.0",
            "test_type": "performance",
        },
    )

    print("=" * 80)
    print(" " * 20 + "PYSTRESS - ADVANCED EXAMPLE")
    print("=" * 80)
    print(f"\n📋 Plan: {plan.name}")
    print(f"📝 Description: {plan.description}")
    print(f"🎯 Target: {plan.request_config.url}")
    print(f"⚡ Workers: {plan.num_workers}")
    print(f"⏱️  Duration: {plan.duration_seconds}s")
    print(f"🚀 Target RPS: {plan.requests_per_second}")
    print(f"📊 Load Pattern: {plan.load_pattern.value}")
    print(f"🔄 Ramp-up: {plan.ramp_up_seconds}s")
    print(f"🏷️  Tags: {plan.tags}")
    print()

    # Execute the stress test with true parallelism
    print("Starting stress test with true parallelism (multi-process)...\n")
    collector = execute_plan(plan, use_processes=True)

    # Display comprehensive results
    print("\n" + "=" * 80)
    print(" " * 25 + "FINAL RESULTS")
    print("=" * 80)

    reporter = ConsoleReporter()
    reporter.print_report(collector.metrics)

    # Check success criteria
    print("\n✅ SUCCESS CRITERIA VALIDATION")
    print("-" * 80)

    passed = True

    if collector.metrics.error_rate > plan.max_error_rate:
        print(f"  ❌ Error rate: {collector.metrics.error_rate * 100:.2f}% "
              f"(max: {plan.max_error_rate * 100:.2f}%)")
        passed = False
    else:
        print(f"  ✅ Error rate: {collector.metrics.error_rate * 100:.2f}% "
              f"(max: {plan.max_error_rate * 100:.2f}%)")

    if plan.max_p95_latency and collector.metrics.timing.p95 > plan.max_p95_latency:
        print(f"  ❌ P95 latency: {collector.metrics.timing.p95:.3f}s "
              f"(max: {plan.max_p95_latency}s)")
        passed = False
    else:
        print(f"  ✅ P95 latency: {collector.metrics.timing.p95:.3f}s "
              f"(max: {plan.max_p95_latency}s)")

    if plan.max_p99_latency and collector.metrics.timing.p99 > plan.max_p99_latency:
        print(f"  ❌ P99 latency: {collector.metrics.timing.p99:.3f}s "
              f"(max: {plan.max_p99_latency}s)")
        passed = False
    else:
        print(f"  ✅ P99 latency: {collector.metrics.timing.p99:.3f}s "
              f"(max: {plan.max_p99_latency}s)")

    print()
    if passed:
        print("  🎉 All success criteria passed!")
    else:
        print("  ⚠️  Some success criteria failed!")

    # Export detailed results to JSON
    print("\n📁 Exporting results...")
    json_reporter = JSONReporter()
    json_reporter.export_json(collector.metrics, "advanced_test_results.json")

    print("\n✨ Stress test complete!")


if __name__ == "__main__":
    main()
