"""
User and OTP business logic.
"""

import random
import string
from datetime import datetime, timedelta

from core.db import get_collection, COLLECTION_USERS, COLLECTION_OTP
from core.security import hash_password, verify_password


def generate_otp(length: int = 6) -> str:
    """Generate numeric OTP."""
    return "".join(random.choices(string.digits, k=length))


def create_user(email: str, password: str, full_name: str) -> dict:
    """
    Create user in MongoDB. Returns user document (without password).
    Raises ValueError if email already exists.
    """
    coll = get_collection(COLLECTION_USERS)
    if coll.find_one({"email": email.lower()}):
        raise ValueError("Email already registered")
    doc = {
        "email": email.lower(),
        "password_hash": hash_password(password),
        "full_name": full_name,
        "email_verified": False,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = coll.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    doc.pop("password_hash", None)
    return doc


def get_user_by_email(email: str) -> dict | None:
    """Get user by email."""
    coll = get_collection(COLLECTION_USERS)
    return coll.find_one({"email": email.lower()})


def get_user_by_id(user_id: str) -> dict | None:
    """Get user by ID."""
    from bson import ObjectId
    coll = get_collection(COLLECTION_USERS)
    try:
        return coll.find_one({"_id": ObjectId(user_id)})
    except Exception:
        return None


def verify_user_credentials(email: str, password: str) -> dict | None:
    """
    Verify email/password. Returns user doc (without password) or None.
    """
    user = get_user_by_email(email)
    if not user or not verify_password(password, user.get("password_hash", "")):
        return None
    user["_id"] = str(user["_id"])
    user.pop("password_hash", None)
    return user


def store_otp(email: str, otp: str, expires_minutes: int = 10) -> None:
    """Store OTP for email verification."""
    coll = get_collection(COLLECTION_OTP)
    coll.update_one(
        {"email": email.lower()},
        {
            "$set": {
                "otp": otp,
                "expires_at": datetime.utcnow() + timedelta(minutes=expires_minutes),
            }
        },
        upsert=True,
    )


def verify_otp(email: str, otp: str) -> bool:
    """Verify OTP and mark email as verified if valid."""
    coll_otp = get_collection(COLLECTION_OTP)
    coll_users = get_collection(COLLECTION_USERS)
    rec = coll_otp.find_one({"email": email.lower()})
    if not rec or rec.get("otp") != otp:
        return False
    if datetime.utcnow() > rec.get("expires_at", datetime.min):
        return False
    # Mark email verified
    coll_users.update_one(
        {"email": email.lower()},
        {"$set": {"email_verified": True, "updated_at": datetime.utcnow()}},
    )
    coll_otp.delete_one({"email": email.lower()})
    return True


def mark_email_verified(email: str) -> None:
    """Mark user email as verified (e.g. after OTP success)."""
    coll = get_collection(COLLECTION_USERS)
    coll.update_one(
        {"email": email.lower()},
        {"$set": {"email_verified": True, "updated_at": datetime.utcnow()}},
    )
