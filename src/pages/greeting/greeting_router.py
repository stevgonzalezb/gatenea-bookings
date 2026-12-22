"""Greeting fragment router — HTMX endpoint that returns a partial."""

from django.http import HttpRequest, HttpResponse

from pages.greeting import greeting_render
from libs.requests.greeting import greeting_request
from libs.utils import logging_util


def get_greeting(request: HttpRequest) -> HttpResponse:
    result = greeting_request.get_greeting()
    if result["status"] != 200:
        logging_util.log_warning_message(
            "Non-200 response",
            module="greeting_router",
            layer="app",
            context={
                "endpoint": "/greeting/",
                "status": result["status"],
                "error": result.get("error"),
                "ip": request.META.get("REMOTE_ADDR"),
                "ua": request.META.get("HTTP_USER_AGENT"),
            },
        )
        return greeting_render.render_greeting_error(request, result["status"])
    return greeting_render.render_greeting_fragment(request, result["data"])
