"""
Interview business logic: create session, questions, evaluate, reports.
"""

from datetime import datetime
import os
import re
from bson import ObjectId

from core.db import (
    get_collection,
    COLLECTION_INTERVIEWS,
    COLLECTION_QUESTIONS,
    COLLECTION_RESPONSES,
    COLLECTION_REPORTS,
    COLLECTION_SCHEDULED,
)
from core.gemini_service import (
    generate_first_question,
    generate_next_question,
    evaluate_answer,
    generate_final_report,
    COMPANIES,
)
from core.email_service import send_interview_report_email
from users.services import get_full_profile


def get_companies():
    """Return list of available companies."""
    return COMPANIES


def create_interview(user_id: str, company: str, mode: str = "HR/Behavioral", resume_text: str = "") -> dict:
    """
    Start new interview. Generates first question via Gemini.
    """
    coll = get_collection(COLLECTION_INTERVIEWS)
    first_question = generate_first_question(company, mode, resume_text)
    time_limit_seconds = int(os.getenv("INTERVIEW_TIME_LIMIT_SECONDS", "300"))
    doc = {
        "user_id": user_id,
        "company": company,
        "mode": mode,
        "resume_text": resume_text,
        "status": "in_progress",
        "current_question_index": 0,
        "questions": [{"text": first_question, "type": "mixed"}],
        "started_at": datetime.utcnow(),
        "time_limit_seconds": time_limit_seconds,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = coll.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return doc


def get_interview(interview_id: str, user_id: str) -> dict | None:
    """Get interview by ID (ensure user owns it)."""
    coll = get_collection(COLLECTION_INTERVIEWS)
    try:
        doc = coll.find_one({"_id": ObjectId(interview_id), "user_id": user_id})
    except Exception:
        return None
    if not doc:
        return None
    doc["_id"] = str(doc["_id"])
    return doc


def get_current_question(interview: dict) -> str | None:
    """Get current question text."""
    idx = interview.get("current_question_index", 0)
    qs = interview.get("questions", [])
    if idx < len(qs):
        return qs[idx].get("text")
    return None


def save_response_and_evaluate(
    interview_id: str,
    user_id: str,
    question: str,
    answer: str,
    duration_seconds: int | None = None,
    body_language: dict | None = None,
) -> dict | None:
    """
    Save user response, evaluate via Gemini, store evaluation, generate next question.
    Returns evaluation dict.
    """
    coll_int = get_collection(COLLECTION_INTERVIEWS)
    coll_resp = get_collection(COLLECTION_RESPONSES)

    interview = get_interview(interview_id, user_id)
    if not interview:
        return None

    company = interview.get("company", "")

    # Calculate filler words
    filler_words_list = ["um", "uh", "like", "literally", "basically", "you know"]
    pattern = r'\b(?:' + '|'.join(filler_words_list) + r')\b'
    filler_matches = re.findall(pattern, answer.lower())
    filler_count = len(filler_matches)

    wpm = None
    if duration_seconds and duration_seconds > 0:
        wpm = int((len(answer.split()) / duration_seconds) * 60)

    evaluation = evaluate_answer(
        company=company, 
        question=question, 
        answer=answer, 
        filler_count=filler_count, 
        wpm=wpm,
        body_language=body_language
    )
    evaluation["filler_count"] = filler_count
    if wpm is not None:
        evaluation["wpm"] = wpm

    # Store response
    resp_doc = {
        "interview_id": interview_id,
        "user_id": user_id,
        "question": question,
        "answer": answer,
        "evaluation": evaluation,
        "created_at": datetime.utcnow(),
    }
    coll_resp.insert_one(resp_doc)

    # Update interview: add evaluation to current question, increment index
    idx = interview.get("current_question_index", 0)
    questions = list(interview.get("questions", []))
    if idx < len(questions):
        questions[idx] = {**questions[idx], "evaluation": evaluation, "answer": answer}
    idx += 1

    # Generate next question (e.g. after 5 questions, end interview)
    max_questions = 5
    if idx >= max_questions:
        # End interview, generate final report
        status = "completed"
        next_question = None
        responses = list(coll_resp.find({"interview_id": interview_id}).sort("created_at", 1))
        question_reports = []
        for r in responses:
            evaluation = r.get("evaluation", {}) or {}
            question_reports.append(
                {
                    "question": r.get("question", ""),
                    "answer": r.get("answer", ""),
                    "score": evaluation.get("score"),
                    "actual_answer": evaluation.get("actual_answer"),
                    "improved_answer": evaluation.get("improved_answer"),
                    "evaluation": evaluation,
                }
            )
        qa_list = [{"question": r["question"], "answer": r["answer"]} for r in responses]
        scores_list = [r.get("evaluation", {}) for r in responses]
        report = generate_final_report(company, qa_list, scores_list)
        report["question_reports"] = question_reports
        coll_report = get_collection(COLLECTION_REPORTS)
        coll_report.insert_one({
            "interview_id": interview_id,
            "user_id": user_id,
            "report": report,
            "created_at": datetime.utcnow(),
        })

        # Send email
        user_profile = get_full_profile(user_id)
        if user_profile and user_profile.get("email"):
            send_interview_report_email(user_profile["email"], company, report.get("overall_score", 0))

    else:
        # Generate next question
        resume_text = interview.get("resume_text", "")
        mode = interview.get("mode", "HR/Behavioral")
        prev_qs = [q.get("text", "") for q in questions]
        question_types = ["hr", "technical", "behavioral", "mixed", "mixed"]
        qtype = question_types[idx % len(question_types)]
        next_question = generate_next_question(company, mode, prev_qs, qtype, resume_text)
        questions.append({"text": next_question, "type": qtype})
        status = "in_progress"

    coll_int.update_one(
        {"_id": ObjectId(interview_id)},
        {
            "$set": {
                "questions": questions,
                "current_question_index": idx,
                "status": status,
                "updated_at": datetime.utcnow(),
            }
        },
    )

    evaluation["next_question"] = next_question
    evaluation["interview_completed"] = status == "completed"
    return evaluation


def get_final_report(interview_id: str, user_id: str) -> dict | None:
    """Get final report for completed interview."""
    coll = get_collection(COLLECTION_REPORTS)
    try:
        doc = coll.find_one({
            "interview_id": interview_id,
            "user_id": user_id,
        })
    except Exception:
        return None
    if not doc:
        return None
    return doc.get("report")


def list_user_interviews(user_id: str) -> list:
    """List all interviews for user."""
    coll = get_collection(COLLECTION_INTERVIEWS)
    cursor = coll.find({"user_id": user_id}).sort("created_at", -1)
    result = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        result.append(doc)
    return result


def end_interview_and_generate_report(interview_id: str, user_id: str) -> dict | None:
    """
    End an in-progress interview early and generate a report
    from whatever responses already exist.
    """
    coll_int = get_collection(COLLECTION_INTERVIEWS)
    coll_resp = get_collection(COLLECTION_RESPONSES)
    coll_report = get_collection(COLLECTION_REPORTS)

    interview = get_interview(interview_id, user_id)
    if not interview:
        return None

    company = interview.get("company", "")
    responses = list(
        coll_resp.find({"interview_id": interview_id, "user_id": user_id}).sort("created_at", 1)
    )
    question_reports = []
    for r in responses:
        evaluation = r.get("evaluation", {}) or {}
        question_reports.append(
            {
                "question": r.get("question", ""),
                "answer": r.get("answer", ""),
                "score": evaluation.get("score"),
                "actual_answer": evaluation.get("actual_answer"),
                "improved_answer": evaluation.get("improved_answer"),
                "evaluation": evaluation,
            }
        )
    qa_list = [{"question": r.get("question", ""), "answer": r.get("answer", "")} for r in responses]
    scores_list = [r.get("evaluation", {}) for r in responses]

    report = generate_final_report(company, qa_list, scores_list)
    report["question_reports"] = question_reports

    coll_report.update_one(
        {"interview_id": interview_id, "user_id": user_id},
        {
            "$set": {
                "report": report,
                "updated_at": datetime.utcnow(),
            },
            "$setOnInsert": {"created_at": datetime.utcnow()},
        },
        upsert=True,
    )

    coll_int.update_one(
        {"_id": ObjectId(interview_id)},
        {
            "$set": {"status": "completed", "updated_at": datetime.utcnow()},
        },
    )

    # Send email
    user_profile = get_full_profile(user_id)
    if user_profile and user_profile.get("email"):
        send_interview_report_email(user_profile["email"], company, report.get("overall_score", 0))

    return report


def generate_evolution_report(user_id: str) -> dict | None:
    """
    Generate an evolution report comparing past interviews for the user.
    Requires at least one completed interview.
    """
    from core.gemini_service import generate_evolution_analysis
    
    # 1. Fetch completed interviews
    interviews = list_user_interviews(user_id)
    completed_interviews = [i for i in interviews if i.get("status") == "completed"]
    if not completed_interviews:
        return None

    # Sort by created_at ascending to show chronological progress
    completed_interviews.sort(key=lambda x: x.get("created_at", ""))

    # 2. Fetch reports for these interviews
    coll_reports = get_collection(COLLECTION_REPORTS)
    interviews_data = []
    
    for i in completed_interviews:
        report_doc = coll_reports.find_one({"interview_id": i["_id"]})
        if report_doc and "report" in report_doc:
            rep = report_doc["report"]
            interviews_data.append({
                "date": i.get("created_at"),
                "company": i.get("company"),
                "mode": i.get("mode"),
                "overall_score": rep.get("overall_score"),
                "strengths": rep.get("strengths", []),
                "weaknesses": rep.get("weaknesses", [])
            })

    if not interviews_data:
        return None

    # 3. Call Gemini to analyze the data
    return generate_evolution_analysis(interviews_data)


def get_career_guidance(user_id: str) -> dict | None:
    """
    Generate career guidance based on user's past interviews and resume.
    """
    from core.gemini_service import generate_career_guidance
    
    interviews = list_user_interviews(user_id)
    completed_interviews = [i for i in interviews if i.get("status") == "completed"]
    
    # Try to find a recent resume
    resume_text = ""
    for i in completed_interviews:
        if i.get("resume_text"):
            resume_text = i.get("resume_text")
            break

    # Fetch reports for these interviews
    coll_reports = get_collection(COLLECTION_REPORTS)
    interviews_data = []
    
    for i in completed_interviews:
        report_doc = coll_reports.find_one({"interview_id": i["_id"]})
        if report_doc and "report" in report_doc:
            rep = report_doc["report"]
            interviews_data.append({
                "date": i.get("created_at"),
                "company": i.get("company"),
                "mode": i.get("mode"),
                "overall_score": rep.get("overall_score"),
                "weaknesses": rep.get("weaknesses", [])
            })

    if not interviews_data and not resume_text:
        return None

    return generate_career_guidance(resume_text, interviews_data)


def schedule_interview(user_id: str, company: str, mode: str, scheduled_at: str) -> dict:
    """Schedule a future mock interview."""
    coll = get_collection(COLLECTION_SCHEDULED)
    doc = {
        "user_id": user_id,
        "company": company,
        "mode": mode,
        "scheduled_at": scheduled_at,  # ISO string expected
        "reminder_sent": False,
        "created_at": datetime.utcnow(),
    }
    result = coll.insert_one(doc)
    doc["_id"] = str(result.inserted_id)

    # Trigger email notification
    try:
        from core.db import COLLECTION_USERS
        from core.email_service import send_schedule_email
        from bson import ObjectId
        user = get_collection(COLLECTION_USERS).find_one({"_id": ObjectId(user_id)})
        if user and "email" in user:
            send_schedule_email(user["email"], company, mode, scheduled_at)
    except Exception as e:
        print(f"Failed to send schedule email: {e}")

    return doc


def list_scheduled_interviews(user_id: str) -> list:
    """List upcoming scheduled interviews for user."""
    coll = get_collection(COLLECTION_SCHEDULED)
    # Fetch all, frontend or backend can filter out past ones.
    cursor = coll.find({"user_id": user_id}).sort("scheduled_at", 1)
    result = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        result.append(doc)
    return result
