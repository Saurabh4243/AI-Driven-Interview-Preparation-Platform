"""
Interview business logic: create session, questions, evaluate, reports.
"""

from datetime import datetime
import os
from bson import ObjectId

from core.db import (
    get_collection,
    COLLECTION_INTERVIEWS,
    COLLECTION_QUESTIONS,
    COLLECTION_RESPONSES,
    COLLECTION_REPORTS,
)
from core.gemini_service import (
    generate_first_question,
    generate_next_question,
    evaluate_answer,
    generate_final_report,
    COMPANIES,
)


def get_companies():
    """Return list of available companies."""
    return COMPANIES


def create_interview(user_id: str, company: str) -> dict:
    """
    Start new interview. Generates first question via Gemini.
    """
    coll = get_collection(COLLECTION_INTERVIEWS)
    first_question = generate_first_question(company)
    time_limit_seconds = int(os.getenv("INTERVIEW_TIME_LIMIT_SECONDS", "300"))
    doc = {
        "user_id": user_id,
        "company": company,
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
    evaluation = evaluate_answer(company=company, question=question, answer=answer)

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
    else:
        # Generate next question
        prev_qs = [q.get("text", "") for q in questions]
        question_types = ["hr", "technical", "behavioral", "mixed", "mixed"]
        qtype = question_types[idx % len(question_types)]
        next_question = generate_next_question(company, prev_qs, qtype)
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

    return report
