"""Greeting fragment render — shapes data for the greeting templates."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def render_greeting_fragment(request: HttpRequest, data: dict) -> HttpResponse:
    return render(
        request,
        "greeting/greeting_fragment.html",
        {"message": data["message"], "time": data["time"]},
    )


def render_greeting_error(request: HttpRequest, status: int) -> HttpResponse:
    response = render(
        request,
        "greeting/greeting_error_fragment.html",
        {"status": status},
    )
    response.status_code = status
    return response
