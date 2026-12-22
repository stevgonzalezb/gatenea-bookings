"""Home page router — Django view for the landing page."""

from django.http import HttpRequest, HttpResponse

from pages.home import home_render
from libs.utils import logging_util


def get_home(request: HttpRequest) -> HttpResponse:
    response = home_render.render_home_page(request)
    if response.status_code != 200:
        logging_util.log_warning_message(
            "Non-200 response",
            module="home_router",
            layer="app",
            context={
                "endpoint": "/",
                "status": response.status_code,
                "ip": request.META.get("REMOTE_ADDR"),
                "ua": request.META.get("HTTP_USER_AGENT"),
            },
        )
    return response
