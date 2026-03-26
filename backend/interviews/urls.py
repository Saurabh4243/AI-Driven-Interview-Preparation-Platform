from django.urls import path
from . import views

urlpatterns = [
    path("companies/", views.companies_list),
    path("start/", views.start_interview),
    path("my/", views.my_interviews),
    path("<str:interview_id>/", views.interview_detail),
    path("<str:interview_id>/submit/", views.submit_answer),
    path("<str:interview_id>/end/", views.end_interview),
    path("<str:interview_id>/report/", views.interview_report),
]
