"""
MongoDB connection and database access.
Uses PyMongo for direct MongoDB operations.
"""

import os
from pymongo import MongoClient
from pymongo.database import Database

# Singleton client instance
_client: MongoClient | None = None


def get_db() -> Database:
    """Get MongoDB database instance."""
    global _client
    db_name = os.getenv("MONGODB_DB_NAME", "interview_platform")
    if _client is None:
        uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        _client = MongoClient(uri)
    return _client[db_name]


def get_collection(name: str):
    """Get a MongoDB collection by name."""
    return get_db()[name]


# Collection names as constants
COLLECTION_USERS = "users"
COLLECTION_OTP = "otp_verification"
COLLECTION_INTERVIEWS = "interviews"
COLLECTION_QUESTIONS = "questions"
COLLECTION_RESPONSES = "responses"
COLLECTION_REPORTS = "reports"
COLLECTION_SCHEDULED = "scheduled_interviews"
