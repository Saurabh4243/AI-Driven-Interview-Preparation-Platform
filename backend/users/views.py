"""
Authentication API views: register, login, OTP verify, token refresh.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.security import create_access_token, create_refresh_token, decode_token
from core.auth_middleware import JWTAuthentication
from users.services import (
    create_user,
    store_otp,
    verify_otp,
    generate_otp,
    get_user_by_email,
    get_user_by_id,
    verify_user_credentials,
)
from core.email_service import send_otp_email


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """
    Register new user. Requires: email, password, full_name.
    Sends OTP to email for verification.
    """
    data = request.data
    email = (data.get("email") or "").strip()
    password = data.get("password")
    full_name = (data.get("full_name") or "").strip()

    if not email or not password:
        return Response(
            {"error": "Email and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if len(password) < 8:
        return Response(
            {"error": "Password must be at least 8 characters"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        user = create_user(email=email, password=password, full_name=full_name)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    otp = generate_otp(6)
    store_otp(email, otp)
    if not send_otp_email(email, otp):
        return Response(
            {"error": "Failed to send OTP email. Check SMTP configuration."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(
        {
            "message": "Registration successful. Please verify your email with the OTP sent.",
            "user_id": user["_id"],
            "email": user["email"],
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def verify_email_otp(request):
    """
    Verify email OTP. Requires: email, otp.
    Returns JWT tokens on success.
    """
    email = (request.data.get("email") or "").strip()
    otp = (request.data.get("otp") or "").strip()

    if not email or not otp:
        return Response(
            {"error": "Email and OTP are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not verify_otp(email, otp):
        return Response(
            {"error": "Invalid or expired OTP"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = get_user_by_email(email)
    if not user:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    user["_id"] = str(user["_id"])
    user.pop("password_hash", None)
    user_id = user["_id"]

    access = create_access_token(user_id=user_id, email=user["email"])
    refresh = create_refresh_token(user_id=user_id)

    return Response({
        "access": access,
        "refresh": refresh,
        "user": {
            "id": user_id,
            "email": user["email"],
            "full_name": user.get("full_name", ""),
            "email_verified": True,
        },
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    """Login with email and password. Returns JWT tokens."""
    email = (request.data.get("email") or "").strip()
    password = request.data.get("password")

    if not email or not password:
        return Response(
            {"error": "Email and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = verify_user_credentials(email, password)
    if not user:
        return Response(
            {"error": "Invalid email or password"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    user_id = str(user["_id"])
    access = create_access_token(user_id=user_id, email=user["email"])
    refresh = create_refresh_token(user_id=user_id)

    return Response({
        "access": access,
        "refresh": refresh,
        "user": {
            "id": user_id,
            "email": user["email"],
            "full_name": user.get("full_name", ""),
            "email_verified": user.get("email_verified", False),
        },
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def resend_otp(request):
    """Resend OTP to email. Requires: email."""
    email = (request.data.get("email") or "").strip()
    if not email:
        return Response(
            {"error": "Email is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = get_user_by_email(email)
    if not user:
        return Response(
            {"error": "No account found with this email"},
            status=status.HTTP_404_NOT_FOUND,
        )

    otp = generate_otp(6)
    store_otp(email, otp)
    if not send_otp_email(email, otp):
        return Response(
            {"error": "Failed to send OTP email. Check SMTP configuration."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response({"message": "OTP sent successfully"})


@api_view(["POST"])
@permission_classes([AllowAny])
def token_refresh(request):
    """Refresh access token using refresh token."""
    refresh_token = request.data.get("refresh")
    if not refresh_token:
        return Response(
            {"error": "Refresh token is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        return Response(
            {"error": "Invalid or expired refresh token"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    user_id = payload.get("user_id")
    user = get_user_by_id(user_id)
    if not user:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    user["_id"] = str(user["_id"])
    access = create_access_token(user_id=user_id, email=user["email"])
    new_refresh = create_refresh_token(user_id=user_id)

    return Response({
        "access": access,
        "refresh": new_refresh,
    })

