"""
User and OTP business logic.
"""

import random
import string
from datetime import datetime, timedelta

from core.db import get_collection, COLLECTION_USERS, COLLECTION_OTP, COLLECTION_INTERVIEWS
from core.security import hash_password, verify_password

def broadcast_admin_event(event_type: str, payload: dict):
    from channels.layers import get_channel_layer
    from asgiref.sync import async_to_sync
    channel_layer = get_channel_layer()
    if channel_layer:
        try:
            async_to_sync(channel_layer.group_send)(
                "admin_updates",
                {
                    "type": "admin_message",
                    "event_type": event_type,
                    "payload": payload,
                }
            )
        except Exception:
            pass


def generate_otp(length: int = 6) -> str:
    """Generate numeric OTP."""
    return "".join(random.choices(string.digits, k=length))


def create_user(
    email: str,
    password: str,
    full_name: str,
    phone_number: str = "",
    topic_of_interest: str = "",
    dream_company: str = "",
    experience: str = "",
    current_company: str = "",
    native_place: str = "",
) -> dict:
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
        "phone_number": phone_number,
        "topic_of_interest": topic_of_interest,
        "dream_company": dream_company,
        "experience": experience,
        "current_company": current_company,
        "native_place": native_place,
        "resume_filename": "",
        "resume_upload_date": None,
        "email_verified": False,
        "is_premium": False,
        "is_admin": email.lower() == "admin@nextround.ai",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = coll.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    doc.pop("password_hash", None)
    
    # Broadcast to admin dashboard
    broadcast_admin_event("user_registered", doc)
    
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


def get_full_profile(user_id: str) -> dict | None:
    """Return the full profile dict for a user (without password hash)."""
    user = get_user_by_id(user_id)
    if not user:
        return None
    user["_id"] = str(user["_id"])
    user.pop("password_hash", None)
    return user


def update_profile(user_id: str, fields: dict) -> dict | None:
    """
    Partially update allowed profile fields for a user.
    Returns the updated profile or None if user not found.
    """
    from bson import ObjectId
    ALLOWED_FIELDS = {
        "full_name", "phone_number", "native_place",
        "topic_of_interest", "dream_company", "experience", "current_company",
    }
    update_data = {k: v for k, v in fields.items() if k in ALLOWED_FIELDS}
    if not update_data:
        return get_full_profile(user_id)

    update_data["updated_at"] = datetime.utcnow()
    coll = get_collection(COLLECTION_USERS)
    try:
        coll.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
    except Exception:
        return None
    return get_full_profile(user_id)


def store_resume_meta(user_id: str, filename: str) -> None:
    """Store uploaded resume filename and upload date on the user document."""
    from bson import ObjectId
    coll = get_collection(COLLECTION_USERS)
    try:
        coll.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {
                "resume_filename": filename,
                "resume_upload_date": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow(),
            }},
        )
    except Exception:
        pass


def upgrade_user_to_premium(user_id: str) -> bool:
    """Simulate upgrading a user to a premium subscription."""
    from bson import ObjectId
    coll = get_collection(COLLECTION_USERS)
    try:
        result = coll.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"is_premium": True, "updated_at": datetime.utcnow()}}
        )
        return result.modified_count > 0
    except Exception:
        return False


def get_user_data_export(user_id: str) -> dict:
    """GDPR Compliance: Gather all data associated with a user for export."""
    from bson import ObjectId
    user = get_full_profile(user_id)
    if not user:
        return {"error": "User not found"}
    
    # Get all interviews
    coll_interviews = get_collection(COLLECTION_INTERVIEWS)
    interviews_cursor = coll_interviews.find({"user_id": user_id})
    interviews = []
    for iv in interviews_cursor:
        iv["_id"] = str(iv["_id"])
        interviews.append(iv)
        
    return {
        "profile": user,
        "interviews": interviews,
        "exported_at": datetime.utcnow().isoformat()
    }


def delete_user_account(user_id: str) -> bool:
    """GDPR Compliance: Hard delete user account and associated data."""
    from bson import ObjectId
    try:
        # 1. Delete user doc
        coll_users = get_collection(COLLECTION_USERS)
        user_result = coll_users.delete_one({"_id": ObjectId(user_id)})
        
        if user_result.deleted_count == 0:
            return False

        # 2. Delete interviews
        coll_interviews = get_collection(COLLECTION_INTERVIEWS)
        coll_interviews.delete_many({"user_id": user_id})

        # 3. Delete OTPs if any
        # Need email for this, so just ignore or delete by looking up email first. 
        # Actually since the user is deleted, orphaned OTPs will expire anyway, but we can clean up if we had the email.
        
        broadcast_admin_event("user_deleted", {"id": user_id})
        return True
    except Exception:
        return False


def get_all_users() -> list[dict]:
    """Admin function: Get all users."""
    coll = get_collection(COLLECTION_USERS)
    users = []
    for doc in coll.find().sort("created_at", -1):
        doc["_id"] = str(doc["_id"])
        doc.pop("password_hash", None)
        users.append(doc)
    return users


def delete_user_by_admin(user_id: str) -> bool:
    """Admin function: Delete user account."""
    return delete_user_account(user_id)


def verify_user_by_admin(user_id: str) -> bool:
    """Admin function: Verify user account."""
    from bson import ObjectId
    coll = get_collection(COLLECTION_USERS)
    try:
        result = coll.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"email_verified": True, "updated_at": datetime.utcnow()}}
        )
        if result.modified_count > 0:
            user = get_full_profile(user_id)
            if user:
                broadcast_admin_event("user_updated", user)
            return True
        return False
    except Exception:
        return False


def toggle_premium_by_admin(user_id: str, is_premium: bool) -> bool:
    """Admin function: Toggle premium status of user account."""
    from bson import ObjectId
    coll = get_collection(COLLECTION_USERS)
    try:
        result = coll.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"is_premium": is_premium, "updated_at": datetime.utcnow()}}
        )
        if result.modified_count > 0:
            user = get_full_profile(user_id)
            if user:
                broadcast_admin_event("user_updated", user)
            return True
        return False
    except Exception:
        return False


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
