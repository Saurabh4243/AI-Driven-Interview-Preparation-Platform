import sys
import os
import django
from dotenv import load_dotenv

load_dotenv(override=True)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.gemini_service import client

try:
    response = client.models.generate_content(model="gemini-flash-latest", contents="Hello")
    print("Latest Flash Success:", response.text[:50])
except Exception as e:
    print("Latest Flash Exception:", type(e), e)

