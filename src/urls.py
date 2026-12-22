"""Django URL routes — map paths to page routers."""

from django.urls import path

from pages.home import home_router
from pages.greeting import greeting_router


urlpatterns = [
    path("", home_router.get_home, name="home"),
    path("greeting/", greeting_router.get_greeting, name="greeting"),
]
