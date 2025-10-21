"""Execution engine for running stress tests with true parallelism."""

import time
import threading
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Optional
import multiprocessing as mp

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    import urllib.request
    import urllib.error

from pystress.core.plan import Plan
from pystress.models.response import Response
from pystress.metrics.collector import MetricsCollector


def _execute_single_request(
    url: str,
    method: str,
    headers: dict,
    body: Optional[str],
    timeout: float,
    verify_ssl: bool,
    follow_redirects: bool,
) -> Response:
    """
    Execute a single HTTP request and return response metrics.

    This function is designed to be called from worker processes to avoid GIL.
    """
    start_time = time.time()
    timestamp = datetime.now()

    try:
        if HTTPX_AVAILABLE:
            # Use httpx for better metrics
            with httpx.Client(verify=verify_ssl, follow_redirects=follow_redirects) as client:
                request_start = time.time()
                response = client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    content=body,
                    timeout=timeout,
                )
                response_time = time.time() - request_start

                return Response(
                    status_code=response.status_code,
                    response_time=response_time,
                    timestamp=timestamp,
                    success=200 <= response.status_code < 400,
                    size_bytes=len(response.content),
                    headers=dict(response.headers),
                    body=response.text if len(response.content) < 10000 else None,
                )
        else:
            # Fallback to urllib (basic implementation)
            request_start = time.time()
            req = urllib.request.Request(url, headers=headers, method=method)

            if body:
                req.data = body.encode() if isinstance(body, str) else body

            try:
                with urllib.request.urlopen(req, timeout=timeout) as response:
                    response_time = time.time() - request_start
                    content = response.read()

                    return Response(
                        status_code=response.status,
                        response_time=response_time,
                        timestamp=timestamp,
                        success=True,
                        size_bytes=len(content),
                        headers=dict(response.headers),
                    )
            except urllib.error.HTTPError as e:
                response_time = time.time() - request_start
                return Response(
                    status_code=e.code,
                    response_time=response_time,
                    timestamp=timestamp,
                    success=False,
                    error=f"HTTP Error: {e.code}",
                )

    except Exception as e:
        response_time = time.time() - start_time
        error_type = type(e).__name__
        return Response(
            status_code=0,
            response_time=response_time,
            timestamp=timestamp,
            success=False,
            error=f"{error_type}: {str(e)}",
        )


def _worker_task(
    plan: Plan,
    worker_id: int,
    total_requests: Optional[int],
    duration: Optional[float],
    start_delay: float,
) -> list:
    """
    Worker task that executes requests according to the plan.

    Returns a list of Response objects.
    """
    # Wait for ramp-up delay
    if start_delay > 0:
        time.sleep(start_delay)

    responses = []
    start_time = time.time()
    request_count = 0

    # Determine when to stop
    if total_requests:
        max_requests = total_requests
        check_duration = False
    else:
        max_requests = float("inf")
        check_duration = True
        max_duration = duration

    while True:
        # Check stopping conditions
        if check_duration:
            if time.time() - start_time >= max_duration:
                break
        else:
            if request_count >= max_requests:
                break

        # Execute request
        response = _execute_single_request(
            url=plan.request_config.url,
            method=plan.request_config.method,
            headers=plan.request_config.headers,
            body=plan.request_config.body,
            timeout=plan.request_config.timeout,
            verify_ssl=plan.request_config.verify_ssl,
            follow_redirects=plan.request_config.follow_redirects,
        )

        responses.append(response)
        request_count += 1

        # Apply delay between requests
        if plan.delay_between_requests > 0:
            time.sleep(plan.delay_between_requests)

        # Rate limiting
        if plan.requests_per_second:
            expected_time = request_count / (plan.requests_per_second / plan.num_workers)
            actual_time = time.time() - start_time
            if actual_time < expected_time:
                time.sleep(expected_time - actual_time)

    return responses


def execute_plan(plan: Plan, use_processes: bool = True) -> MetricsCollector:
    """
    Execute a stress test plan with true parallelism.

    Args:
        plan: The stress test plan to execute
        use_processes: If True, use ProcessPoolExecutor for true parallelism (no GIL).
                      If False, use ThreadPoolExecutor (subject to GIL).

    Returns:
        MetricsCollector with comprehensive statistics
    """
    collector = MetricsCollector()

    print(f"Starting stress test: {plan.name}")
    print(f"Workers: {plan.num_workers}")
    print(f"Target: {plan.request_config.url}")

    if plan.total_requests():
        print(f"Total requests: {plan.total_requests()}")
    if plan.duration_seconds:
        print(f"Duration: {plan.duration_seconds}s")

    # Calculate worker start delays for ramp-up
    worker_delays = []
    if plan.ramp_up_seconds > 0:
        for i in range(plan.num_workers):
            delay = (i / plan.num_workers) * plan.ramp_up_seconds
            worker_delays.append(delay)
    else:
        worker_delays = [0] * plan.num_workers

    # Choose executor type
    ExecutorClass = ProcessPoolExecutor if use_processes else ThreadPoolExecutor

    # Submit worker tasks
    with ExecutorClass(max_workers=plan.num_workers) as executor:
        futures = []

        for worker_id in range(plan.num_workers):
            future = executor.submit(
                _worker_task,
                plan,
                worker_id,
                plan.requests_per_worker,
                plan.duration_seconds,
                worker_delays[worker_id],
            )
            futures.append(future)

        # Progress reporting thread
        stop_reporting = threading.Event()

        def report_progress():
            while not stop_reporting.is_set():
                time.sleep(plan.report_interval)
                snapshot = collector.get_snapshot()
                print(f"Progress: {snapshot.total_requests} requests, "
                      f"{snapshot.requests_per_second:.1f} RPS, "
                      f"{snapshot.success_rate * 100:.1f}% success")

        if plan.verbose:
            reporter_thread = threading.Thread(target=report_progress, daemon=True)
            reporter_thread.start()

        # Collect results as they complete
        completed_workers = 0
        for future in as_completed(futures):
            try:
                responses = future.result()
                for response in responses:
                    collector.record_response(response)

                completed_workers += 1
                collector.update_active_workers(plan.num_workers - completed_workers)

            except Exception as e:
                print(f"Worker failed with error: {e}")

        # Stop progress reporting
        if plan.verbose:
            stop_reporting.set()

    # Finalize metrics
    collector.finalize()

    print(f"\nStress test completed!")
    print(f"Total requests: {collector.metrics.total_requests}")
    print(f"Success rate: {collector.metrics.success_rate * 100:.2f}%")
    print(f"Average RPS: {collector.metrics.requests_per_second:.2f}")

    return collector
