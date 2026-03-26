"""
Custom JWT authentication for DRF using MongoDB users.
"""

from rest_framework import authentication

from core.security import decode_token
from core.db import get_collection
from bson import ObjectId


class AuthenticatedMongoUser:
    """
    Lightweight user wrapper compatible with DRF permission checks.
    """

    def __init__(self, user_doc: dict):
        for key, value in user_doc.items():
            setattr(self, key, value)
        # Common aliases used across code
        self.id = user_doc.get("_id")
        self.pk = user_doc.get("_id")
        self.is_authenticated = True
        self.is_anonymous = False


class JWTAuthentication(authentication.BaseAuthentication):
    """
    Authenticate requests using JWT in Authorization header.
    """

    def authenticate(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION")
        if not auth_header or not auth_header.startswith("Bearer "):
            return None

        token = auth_header.split(" ")[1]
        payload = decode_token(token)
        if not payload:
            # Treat invalid token as anonymous so AllowAny endpoints still work.
            return None

        user_id = payload.get("user_id")
        if not user_id:
            return None

        coll = get_collection("users")
        try:
            user_doc = coll.find_one({"_id": ObjectId(user_id)})
        except Exception:
            return None

        if not user_doc:
            return None

        user_doc["_id"] = str(user_doc["_id"])
        user_doc.pop("password_hash", None)

        user = AuthenticatedMongoUser(user_doc)
        return (user, token)
