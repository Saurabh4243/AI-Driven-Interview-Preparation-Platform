from django.urls import re_path
from . import consumers as iv_consumers
from users import consumers as user_consumers

websocket_urlpatterns = [
    re_path(r'ws/admin/$', user_consumers.AdminConsumer.as_asgi()),
    re_path(r'ws/interviews/(?P<interview_id>[\w-]+)/$', iv_consumers.InterviewConsumer.as_asgi()),
]
