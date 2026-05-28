import os
import sys
import django

sys.path.append("/Users/saurabhkothule/Desktop/interviewer/backend")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from users.services import create_user, get_user_by_email, mark_email_verified
from core.db import get_collection, COLLECTION_USERS
from core.security import hash_password

email = "admin@nextround.ai"
password = "AdminPassword123!"

user = get_user_by_email(email)
if user:
    coll = get_collection(COLLECTION_USERS)
    coll.update_one(
        {"email": email},
        {"$set": {
            "password_hash": hash_password(password),
            "email_verified": True,
            "is_admin": True
        }}
    )
    print("Admin user successfully updated.")
else:
    create_user(
        email=email,
        password=password,
        full_name="System Administrator",
    )
    mark_email_verified(email)
    print("Admin user successfully created.")

print(f"You can now login with:\nEmail: {email}\nPassword: {password}")
