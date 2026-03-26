from django.urls import path

from .help_views import help

urlpatterns = [
    path("help/", help),
]

