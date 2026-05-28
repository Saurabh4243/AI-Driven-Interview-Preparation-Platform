from django.urls import path
from . import views

urlpatterns = [
    path("register/",       views.register),
    path("login/",          views.login),
    path("verify-otp/",     views.verify_email_otp),
    path("resend-otp/",     views.resend_otp),
    path("token/refresh/",  views.token_refresh),
    path("me/",             views.me),
    path("upload-resume/",  views.upload_resume),
    path("upgrade/",        views.upgrade_premium),
    path("export-data/",    views.export_data),
    path("delete-account/", views.delete_account),
    
    # Admin endpoints
    path("all/", views.all_users),
    path("<str:user_id>/", views.admin_delete_user),
    path("<str:user_id>/verify/", views.admin_verify_user),
    path("<str:user_id>/premium/", views.admin_toggle_premium),
]
