"""Greeting use case — orchestrates greeting_service into a response.

The request layer is the single entry point for a use case. Routers
call this; this calls services. Returns a status dict.
"""

from libs.services import greeting_service
from libs.utils import logging_util


def get_greeting() -> dict:
    greeting = greeting_service.get_greeting()
    if greeting is None:
        logging_util.log_warning_message(
            "get_greeting returned 500",
            module="greeting_request",
            layer="request",
            context={"reason": "service_returned_none"},
        )
        return {"status": 500, "error": "greeting_unavailable"}
    return {"status": 200, "data": greeting}
