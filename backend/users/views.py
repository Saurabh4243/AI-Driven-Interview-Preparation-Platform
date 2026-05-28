"""
Authentication API views: register, login, OTP verify, token refresh, profile management.
"""

import os
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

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
    get_full_profile,
    update_profile,
    store_resume_meta,
    upgrade_user_to_premium,
    get_user_data_export,
    delete_user_account,
    get_all_users,
    delete_user_by_admin,
    verify_user_by_admin,
    toggle_premium_by_admin,
)
from core.email_service import send_otp_email


# ── Helper: build the full user payload returned to the frontend ──────────────
def _user_payload(user: dict) -> dict:
    return {
        "id":               str(user.get("_id", "")),
        "email":            user.get("email", ""),
        "full_name":        user.get("full_name", ""),
        "phone_number":     user.get("phone_number", ""),
        "native_place":     user.get("native_place", ""),
        "current_company":  user.get("current_company", ""),
        "experience":       user.get("experience", ""),
        "dream_company":    user.get("dream_company", ""),
        "topic_of_interest":user.get("topic_of_interest", ""),
        "resume_filename":  user.get("resume_filename", ""),
        "resume_upload_date": user.get("resume_upload_date", None),
        "email_verified":   user.get("email_verified", False),
        "is_premium":       user.get("is_premium", False),
        "is_admin":         user.get("is_admin", False),
    }


# ── Register ──────────────────────────────────────────────────────────────────
@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """
    Register new user. Requires: email, password, full_name.
    Sends OTP to email for verification.
    """
    data = request.data
    email           = (data.get("email") or "").strip()
    password        = data.get("password")
    full_name       = (data.get("full_name") or "").strip()
    phone_number    = (data.get("phone_number") or "").strip()
    topic_of_interest = (data.get("topic_of_interest") or "").strip()
    dream_company   = (data.get("dream_company") or "").strip()
    experience      = (data.get("experience") or "").strip()
    current_company = (data.get("current_company") or "").strip()
    native_place    = (data.get("native_place") or "").strip()

    if not email or not password:
        return Response({"error": "Email and password are required"}, status=status.HTTP_400_BAD_REQUEST)
    if len(password) < 8:
        return Response({"error": "Password must be at least 8 characters"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = create_user(
            email=email, password=password, full_name=full_name,
            phone_number=phone_number, topic_of_interest=topic_of_interest,
            dream_company=dream_company, experience=experience,
            current_company=current_company, native_place=native_place,
        )
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    otp = generate_otp(6)
    store_otp(email, otp)
    if not send_otp_email(email, otp):
        return Response({"error": "Failed to send OTP email. Check SMTP configuration."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response(
        {"message": "Registration successful. Please verify your email with the OTP sent.", "user_id": user["_id"], "email": user["email"]},
        status=status.HTTP_201_CREATED,
    )


# ── Verify OTP ────────────────────────────────────────────────────────────────
@api_view(["POST"])
@permission_classes([AllowAny])
def verify_email_otp(request):
    """Verify email OTP. Returns JWT tokens + full user profile on success."""
    email = (request.data.get("email") or "").strip()
    otp   = (request.data.get("otp")   or "").strip()

    if not email or not otp:
        return Response({"error": "Email and OTP are required"}, status=status.HTTP_400_BAD_REQUEST)

    if not verify_otp(email, otp):
        return Response({"error": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)

    user = get_user_by_email(email)
    if not user:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    user["_id"] = str(user["_id"])
    user.pop("password_hash", None)
    user_id = user["_id"]

    access  = create_access_token(user_id=user_id, email=user["email"])
    refresh = create_refresh_token(user_id=user_id)

    return Response({"access": access, "refresh": refresh, "user": _user_payload(user)})


# ── Login ─────────────────────────────────────────────────────────────────────
@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    """Login with email and password. Returns JWT tokens + full user profile."""
    email    = (request.data.get("email")    or "").strip()
    password =  request.data.get("password")

    if not email or not password:
        return Response({"error": "Email and password are required"}, status=status.HTTP_400_BAD_REQUEST)

    user = verify_user_credentials(email, password)
    if not user:
        return Response({"error": "Invalid email or password"}, status=status.HTTP_401_UNAUTHORIZED)

    user_id = str(user["_id"])
    access  = create_access_token(user_id=user_id, email=user["email"])
    refresh = create_refresh_token(user_id=user_id)

    return Response({"access": access, "refresh": refresh, "user": _user_payload(user)})


# ── Resend OTP ────────────────────────────────────────────────────────────────
@api_view(["POST"])
@permission_classes([AllowAny])
def resend_otp(request):
    """Resend OTP to email. Requires: email."""
    email = (request.data.get("email") or "").strip()
    if not email:
        return Response({"error": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)

    user = get_user_by_email(email)
    if not user:
        return Response({"error": "No account found with this email"}, status=status.HTTP_404_NOT_FOUND)

    otp = generate_otp(6)
    store_otp(email, otp)
    if not send_otp_email(email, otp):
        return Response({"error": "Failed to send OTP email."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({"message": "OTP sent successfully"})


# ── Token Refresh ─────────────────────────────────────────────────────────────
@api_view(["POST"])
@permission_classes([AllowAny])
def token_refresh(request):
    """Refresh access token using refresh token."""
    refresh_token = request.data.get("refresh")
    if not refresh_token:
        return Response({"error": "Refresh token is required"}, status=status.HTTP_400_BAD_REQUEST)

    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        return Response({"error": "Invalid or expired refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

    user_id = payload.get("user_id")
    user    = get_user_by_id(user_id)
    if not user:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    user["_id"] = str(user["_id"])
    access      = create_access_token(user_id=user_id, email=user["email"])
    new_refresh = create_refresh_token(user_id=user_id)

    return Response({"access": access, "refresh": new_refresh})


# ── Profile (GET / PATCH) ─────────────────────────────────────────────────────
@api_view(["GET", "PATCH"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def me(request):
    """
    GET  /api/users/me/ — Return full profile for the authenticated user.
    PATCH /api/users/me/ — Update allowed profile fields.
    """
    user_id = str(request.user.id)

    if request.method == "GET":
        profile = get_full_profile(user_id)
        if not profile:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"user": _user_payload(profile)})

    # PATCH
    updated = update_profile(user_id, request.data)
    if not updated:
        return Response({"error": "Update failed"}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"user": _user_payload(updated), "message": "Profile updated successfully"})


# ── Upload Resume ─────────────────────────────────────────────────────────────
@api_view(["POST"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def upload_resume(request):
    """
    POST /api/users/upload-resume/
    Accepts a multipart PDF file ('resume') and stores it in media/resumes/.
    """
    user_id = str(request.user.id)
    resume_file = request.FILES.get("resume")
    if not resume_file:
        return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

    if not resume_file.name.lower().endswith(".pdf"):
        return Response({"error": "Only PDF files are accepted"}, status=status.HTTP_400_BAD_REQUEST)

    # Save to media/resumes/<user_id>_<original_name>
    save_dir = os.path.join("media", "resumes")
    os.makedirs(save_dir, exist_ok=True)
    safe_name = f"{user_id}_{resume_file.name}"
    save_path = os.path.join(save_dir, safe_name)

    with open(save_path, "wb") as f:
        for chunk in resume_file.chunks():
            f.write(chunk)

    store_resume_meta(user_id, resume_file.name)

    return Response({
        "message": "Resume uploaded successfully",
        "filename": resume_file.name,
    })


# ── Premium Subscription (Simulated) ──────────────────────────────────────────
@api_view(["POST"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def upgrade_premium(request):
    """
    POST /api/users/upgrade/
    Simulates a premium upgrade.
    """
    user_id = str(request.user.id)
    success = upgrade_user_to_premium(user_id)
    if not success:
        return Response({"error": "Upgrade failed"}, status=status.HTTP_400_BAD_REQUEST)
    
    updated_profile = get_full_profile(user_id)
    return Response({
        "message": "Upgraded to Premium successfully!",
        "user": _user_payload(updated_profile)
    })


# ── GDPR Compliance: Data Export & Account Deletion ───────────────────────────
@api_view(["GET"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def export_data(request):
    """
    GET /api/users/export-data/
    Returns a complete JSON dump of user's personal data and interview history.
    """
    user_id = str(request.user.id)
    data = get_user_data_export(user_id)
    if "error" in data:
        return Response(data, status=status.HTTP_404_NOT_FOUND)
    
    return Response(data)


@api_view(["DELETE"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_account(request):
    """
    DELETE /api/users/delete-account/
    Hard deletes the user's account and all associated data.
    """
    user_id = str(request.user.id)
    success = delete_user_account(user_id)
    if not success:
        return Response({"error": "Account deletion failed"}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({"message": "Account successfully deleted. We're sorry to see you go."})


# ── Admin Routes ──────────────────────────────────────────────────────────────

def _is_admin(user_id: str) -> bool:
    user = get_full_profile(user_id)
    return user and user.get("is_admin", False)

@api_view(["GET"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def all_users(request):
    """Admin only: Get all users."""
    if not _is_admin(str(request.user.id)):
        return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
    
    users = get_all_users()
    return Response({"users": [_user_payload(u) for u in users]})

@api_view(["DELETE"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def admin_delete_user(request, user_id):
    """Admin only: Delete any user by ID."""
    if not _is_admin(str(request.user.id)):
        return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
    
    success = delete_user_by_admin(user_id)
    if not success:
        return Response({"error": "Failed to delete user"}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({"message": "User deleted successfully."})


@api_view(["PATCH"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def admin_verify_user(request, user_id):
    """Admin only: Verify any user by ID."""
    if not _is_admin(str(request.user.id)):
        return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
    
    success = verify_user_by_admin(user_id)
    if not success:
        return Response({"error": "Failed to verify user"}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({"message": "User verified successfully."})


@api_view(["PATCH"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def admin_toggle_premium(request, user_id):
    """Admin only: Toggle premium status of any user by ID."""
    if not _is_admin(str(request.user.id)):
        return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
    
    is_premium = request.data.get("is_premium", False)
    success = toggle_premium_by_admin(user_id, is_premium)
    if not success:
        return Response({"error": "Failed to update premium status"}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({"message": f"User premium status updated to {is_premium}."})

