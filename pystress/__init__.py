"""PyStress - A Python library for stress-testing REST APIs using true parallelism."""

__version__ = "0.1.0"

from pystress.core.plan import Plan, RequestConfig
from pystress.core.executor import execute_plan
from pystress.reporters.console import ConsoleReporter
from pystress.reporters.json_reporter import JSONReporter

__all__ = [
    "Plan",
    "RequestConfig",
    "execute_plan",
    "ConsoleReporter",
    "JSONReporter",
]
