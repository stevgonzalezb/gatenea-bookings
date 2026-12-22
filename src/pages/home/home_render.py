"""Home page render — shapes data for the home template."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def render_home_page(request: HttpRequest) -> HttpResponse:
    return render(request, "home/home_page.html", {})
