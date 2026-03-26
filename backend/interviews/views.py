"""
Interview API views.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from interviews.services import (
    get_companies,
    create_interview,
    get_interview,
    get_current_question,
    save_response_and_evaluate,
    get_final_report,
    list_user_interviews,
    end_interview_and_generate_report,
)


@api_view(["GET"])
@permission_classes([AllowAny])
def companies_list(request):
    """List available companies for interview."""
    return Response({"companies": get_companies()})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def start_interview(request):
    """
    Start new interview. Requires: company (str).
    Returns interview with first question.
    """
    company = (request.data.get("company") or "").strip()
    companies = get_companies()
    if not company or company not in companies:
        return Response(
            {"error": f"Invalid company. Choose from: {', '.join(companies)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user_id = str(request.user._id) if hasattr(request.user, "_id") else getattr(request.user, "id", None)
    if not user_id:
        # JWTAuthentication sets request.user as object with attrs from doc
        user_id = getattr(request.user, "_id", None) or request.user.__dict__.get("_id")
    if not user_id:
        return Response({"error": "User not found"}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        interview = create_interview(user_id=user_id, company=company)
    except ValueError as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        return Response(
            {"error": f"Failed to start interview: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response({
        "interview": {
            "id": interview["_id"],
            "company": interview["company"],
            "status": interview["status"],
            "current_question": interview["questions"][0]["text"],
            "started_at": interview.get("started_at").isoformat() if interview.get("started_at") else None,
            "time_limit_seconds": interview.get("time_limit_seconds"),
        },
    }, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def interview_detail(request, interview_id):
    """Get interview details and current question."""
    user_id = _get_user_id(request)
    if not user_id:
        return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    interview = get_interview(interview_id, user_id)
    if not interview:
        return Response({"error": "Interview not found"}, status=status.HTTP_404_NOT_FOUND)

    current_q = get_current_question(interview)
    return Response({
        "interview": {
            "id": interview["_id"],
            "company": interview["company"],
            "status": interview["status"],
            "current_question_index": interview.get("current_question_index", 0),
            "current_question": current_q,
            "questions": interview.get("questions", []),
            "started_at": interview.get("started_at").isoformat() if interview.get("started_at") else None,
            "time_limit_seconds": interview.get("time_limit_seconds"),
        },
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def submit_answer(request, interview_id):
    """
    Submit answer for current question.
    Requires: question (str), answer (str).
    Returns evaluation and next question (or report if completed).
    """
    user_id = _get_user_id(request)
    if not user_id:
        return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    question = (request.data.get("question") or "").strip()
    answer = (request.data.get("answer") or "").strip()

    if not question or not answer:
        return Response(
            {"error": "Question and answer are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    result = save_response_and_evaluate(
        interview_id=interview_id,
        user_id=user_id,
        question=question,
        answer=answer,
    )
    if not result:
        return Response({"error": "Interview not found"}, status=status.HTTP_404_NOT_FOUND)

    next_q = result.pop("next_question", None)
    completed = result.pop("interview_completed", False)
    resp = {"evaluation": result}
    if next_q:
        resp["next_question"] = next_q
    if completed:
        report = get_final_report(interview_id, user_id)
        resp["report"] = report
    return Response(resp)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def interview_report(request, interview_id):
    """Get final report for completed interview."""
    user_id = _get_user_id(request)
    if not user_id:
        return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    report = get_final_report(interview_id, user_id)
    if not report:
        return Response(
            {"error": "Report not found or interview not completed"},
            status=status.HTTP_404_NOT_FOUND,
        )
    return Response({"report": report})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_interviews(request):
    """List user's interviews."""
    user_id = _get_user_id(request)
    if not user_id:
        return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    interviews = list_user_interviews(user_id)
    return Response({
        "interviews": [
            {
                "id": i["_id"],
                "company": i["company"],
                "status": i["status"],
                "created_at": i.get("created_at").isoformat() if i.get("created_at") else None,
            }
            for i in interviews
        ],
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def end_interview(request, interview_id):
    """
    End an interview early (Exit button) and generate report from answers so far.
    """
    user_id = _get_user_id(request)
    if not user_id:
        return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    report = end_interview_and_generate_report(interview_id, user_id)
    if not report:
        return Response({"error": "Interview not found"}, status=status.HTTP_404_NOT_FOUND)

    return Response({"report": report}, status=status.HTTP_200_OK)


def _get_user_id(request):
    """Extract user_id from request.user (set by JWTAuthentication)."""
    user = request.user
    if hasattr(user, "_id"):
        return str(user._id)
    if hasattr(user, "id"):
        return str(user.id)
    return user.__dict__.get("_id") or user.__dict__.get("id")
