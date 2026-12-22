"""Django middleware that sets a fresh trace_id per request.

Reads/writes via contextvars in logging_util — no layer passes
the trace_id; every log call picks it up automatically.
"""

from libs.utils import logging_util


class TraceIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        logging_util.set_trace_id()
        return self.get_response(request)
