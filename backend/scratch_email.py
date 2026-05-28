import os
from dotenv import load_dotenv
load_dotenv()
from core.email_service import _send_via_smtp
print(_send_via_smtp("test@example.com", "123456"))
