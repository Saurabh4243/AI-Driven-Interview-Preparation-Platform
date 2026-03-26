from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register),
    path("login/", views.login),
    path("verify-otp/", views.verify_email_otp),
    path("resend-otp/", views.resend_otp),
    path("token/refresh/", views.token_refresh),
]
