"""Greeting service — generates the demo greeting payload.

Placeholder service that produces a fresh greeting each call.
Returns dict on success, None on failure.
"""

from datetime import datetime

from libs.utils import logging_util


def get_greeting() -> dict | None:
    try:
        return {
            "message": "Hello from Django + HTMX!",
            "time": datetime.now().strftime("%H:%M:%S"),
            "source": "libs.services.greeting_service",
        }
    except Exception as exc:
        logging_util.log_error_message(
            "greeting_generation_failed",
            module="greeting_service",
            layer="service",
            context={"error": str(exc)},
        )
        return None
