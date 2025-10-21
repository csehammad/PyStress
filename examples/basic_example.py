"""Basic example of using PyStress for API stress testing."""

from pystress import Plan, RequestConfig, execute_plan
from pystress.reporters.console import ConsoleReporter
from pystress.reporters.json_reporter import JSONReporter


def main():
    """Run a basic stress test."""

    # Create a request configuration
    request_config = RequestConfig(
        url="https://httpbin.org/get",
        method="GET",
        headers={
            "User-Agent": "PyStress/0.1.0",
            "Accept": "application/json",
        },
        timeout=10.0,
    )

    # Create a stress test plan
    plan = Plan(
        name="Basic HTTP GET Test",
        request_config=request_config,
        num_workers=5,
        requests_per_worker=20,  # 5 workers * 20 requests = 100 total
        verbose=True,
        report_interval=2.0,
    )

    print(f"Plan: {plan.name}")
    print(f"Total requests to be made: {plan.total_requests()}")
    print(f"Estimated duration: {plan.estimated_duration()}")
    print()

    # Execute the stress test
    collector = execute_plan(plan, use_processes=True)

    # Display results
    reporter = ConsoleReporter()
    reporter.print_report(collector.metrics)

    # Export to JSON
    json_reporter = JSONReporter()
    json_reporter.export_json(collector.metrics, "basic_test_results.json")


if __name__ == "__main__":
    main()
