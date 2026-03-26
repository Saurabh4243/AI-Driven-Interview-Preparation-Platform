from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.gemini_service import generate_help_response


@api_view(["POST"])
@permission_classes([AllowAny])
def help(request):
    """
    Interview help/chat endpoint.
    Expects: { message: string, company?: string }
    Returns: { reply: string }
    """
    message = (request.data.get("message") or "").strip()
    company = request.data.get("company") or None

    if not message:
        return Response(
            {"error": "message is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    reply = generate_help_response(message=message, company=company)
    return Response({"reply": reply}, status=status.HTTP_200_OK)

