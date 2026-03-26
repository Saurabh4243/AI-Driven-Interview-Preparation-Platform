"""
Gemini API integration for interview questions and evaluation.
"""

import os
import json
import google.generativeai as genai

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Company options for interview
COMPANIES = ["TCS", "Accenture", "L&T", "LTM", "Infosys", "Wipro"]
_SELECTED_MODEL_NAME: str | None = None
FALLBACK_QUESTIONS = [
    "Tell me about yourself and why you want this role.",
    "Explain one technical project you worked on and your contribution.",
    "How do you debug a production issue under time pressure?",
    "Describe a conflict in a team and how you resolved it.",
    "What are your strengths and one area you are currently improving?",
]


def _fallback_question(previous_questions: list[str]) -> str:
    for q in FALLBACK_QUESTIONS:
        if q not in previous_questions:
            return q
    return "Can you walk me through your most recent project and your key learnings?"


def _fallback_evaluation(answer: str) -> dict:
    word_count = len(answer.split())
    base = 6 if word_count >= 40 else 5 if word_count >= 20 else 4
    return {
        "score": base,
        "confidence": base,
        "clarity": base,
        "technical_accuracy": max(3, base - 1),
        "communication": base,
        "mistakes": ["AI evaluation fallback mode was used due to API limit."],
        "suggestions": [
            "Add a concrete example with measurable impact.",
            "Structure your answer using Situation, Action, and Result.",
            "Keep your answer concise and technically specific.",
        ],
        "improved_answer": "I approached this by clarifying the problem, implementing a solution with testing, and measuring results to ensure reliability and impact.",
    }


def _fallback_report(individual_scores: list[dict]) -> dict:
    if not individual_scores:
        overall = 50
    else:
        total = sum(float(s.get("score", 5)) for s in individual_scores)
        overall = int(round((total / (len(individual_scores) * 10)) * 100))
    return {
        "overall_score": overall,
        "strengths": ["Consistent participation", "Clear intent in responses", "Good learning attitude"],
        "weaknesses": ["Limited detail in examples", "Can improve technical depth", "Needs stronger structured communication"],
        "improvements": [
            "Use STAR framework for behavioral answers.",
            "Include architecture, trade-offs, and outcomes in technical answers.",
            "Practice concise storytelling with 60-90 second responses.",
        ],
        "recommended_topics": ["Data structures and algorithms", "System design basics", "Behavioral interview practice"],
    }


def _get_model():
    """Get configured Gemini model."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in environment")
    global _SELECTED_MODEL_NAME
    if _SELECTED_MODEL_NAME:
        return genai.GenerativeModel(_SELECTED_MODEL_NAME)

    # Prefer commonly available fast models first.
    preferred = [
        "gemini-1.5-flash",
        "gemini-1.5-flash-latest",
        "gemini-1.5-pro",
        "gemini-1.5-pro-latest",
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
    ]

    available_generate_models: list[str] = []
    try:
        for m in genai.list_models():
            methods = getattr(m, "supported_generation_methods", []) or []
            if "generateContent" in methods and getattr(m, "name", ""):
                # API returns "models/<name>"; GenerativeModel accepts "<name>"
                available_generate_models.append(m.name.replace("models/", ""))
    except Exception as exc:
        raise ValueError(f"Unable to list Gemini models for this API key: {exc}") from exc

    if not available_generate_models:
        raise ValueError("No Gemini models with generateContent support are available for this API key.")

    for name in preferred:
        if name in available_generate_models:
            _SELECTED_MODEL_NAME = name
            return genai.GenerativeModel(_SELECTED_MODEL_NAME)

    # Fallback to first available model.
    _SELECTED_MODEL_NAME = available_generate_models[0]
    return genai.GenerativeModel(_SELECTED_MODEL_NAME)


def generate_first_question(company: str) -> str:
    """
    Generate the first interview question based on company.
    Returns a single question string.
    """
    try:
        model = _get_model()
        prompt = f"""You are a professional technical interviewer at {company}.

Start a mock interview. Ask the FIRST question only - one at a time.
The question should be appropriate for {company} and can be:
- An HR/introduction question (e.g., "Tell me about yourself")
- A technical question relevant to {company}'s domain
- A behavioral question

Respond with ONLY the question text. No numbering, no preamble, just the question."""
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return _fallback_question(previous_questions=[])


def generate_next_question(company: str, previous_questions: list[str], question_type: str = "mixed") -> str:
    """
    Generate the next interview question.
    question_type: "hr" | "technical" | "behavioral" | "mixed"
    """
    try:
        model = _get_model()
        prev_str = "\n".join(f"- {q}" for q in previous_questions[-5:])  # Last 5 questions
        type_instruction = {
            "hr": "Ask an HR or introduction-style question.",
            "technical": "Ask a technical question relevant to software/IT.",
            "behavioral": "Ask a behavioral/situational question (STAR method).",
            "mixed": "Ask a mix - can be HR, technical, or behavioral.",
        }.get(question_type, "Ask a relevant follow-up question.")

        prompt = f"""You are a professional interviewer at {company}.

Previous questions already asked:
{prev_str or "None yet"}

{type_instruction}
Do NOT repeat any of the previous questions.
Respond with ONLY the question text. No numbering, no preamble."""
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return _fallback_question(previous_questions=previous_questions)


def evaluate_answer(
    company: str,
    question: str,
    answer: str,
) -> dict:
    """
    Evaluate candidate's answer and return structured feedback.
    Returns: { score, confidence, clarity, technical_accuracy, communication,
               mistakes, suggestions, improved_answer }
    """
    try:
        model = _get_model()
        prompt = f"""You are evaluating a candidate's interview answer for {company}.

QUESTION: {question}
CANDIDATE'S ANSWER: {answer}

Evaluate and respond with a valid JSON object (no markdown, no code block) with these exact keys:
- score: number 0-10 (overall)
- confidence: number 0-10
- clarity: number 0-10
- technical_accuracy: number 0-10
- communication: number 0-10
- mistakes: array of strings (list specific mistakes, empty array if none)
- suggestions: array of strings (actionable improvement tips)
- improved_answer: string (ideal/sample improved answer)"""
        response = model.generate_content(prompt)
        text = response.text.strip()
        # Remove markdown code blocks if present
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception:
        return _fallback_evaluation(answer)


def generate_final_report(
    company: str,
    questions_and_answers: list[dict],
    individual_scores: list[dict],
) -> dict:
    """
    Generate final interview report.
    questions_and_answers: [{question, answer}, ...]
    individual_scores: list of evaluation dicts from evaluate_answer
    Returns: { overall_score, strengths, weaknesses, improvements, recommended_topics }
    """
    try:
        model = _get_model()
        qa_str = "\n".join(
            f"Q: {qa['question']}\nA: {qa['answer']}" for qa in questions_and_answers
        )
        scores_str = json.dumps(individual_scores, indent=2)

        prompt = f"""You are generating a final interview report for a candidate who interviewed at {company}.

Questions and Answers:
{qa_str}

Individual Evaluations:
{scores_str}

Generate a final report as a valid JSON object (no markdown) with:
- overall_score: number 0-100 (percentage)
- strengths: array of strings (3-5 key strengths)
- weaknesses: array of strings (3-5 areas to improve)
- improvements: array of strings (actionable suggestions)
- recommended_topics: array of strings (topics to study for improvement)"""
        response = model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception:
        return _fallback_report(individual_scores)


def generate_help_response(message: str, company: str | None = None) -> str:
    """
    Generate short interview coach guidance.
    Falls back to static guidance on API errors/quota limits.
    """
    lowered = (message or "").lower()
    # Deterministic troubleshooting for common STT/voice issues.
    voice_issue_keywords = [
        "voice-to-text",
        "voice to text",
        "speech",
        "stt",
        "translation",
        "record",
        "microphone permission",
        "not allowed",
        "not-allowed",
        "mic",
    ]
    if any(k in lowered for k in voice_issue_keywords):
        return (
            "Sure. Here are quick fixes for voice-to-text (Indian English) on Chrome:\n"
            "- First, refresh permissions: reload the page and allow microphone access.\n"
            "- Click **Voice** (STT) once without recording to confirm text appears.\n"
            "- If STT works alone but not while recording, start STT first, then click **Record Answer**.\n"
            "- Make sure no other tab/app is using the microphone (Zoom/Meet/etc.).\n"
            "- Speak in short phrases (1-2 sentences) and wait for the transcript to update.\n"
            "Tell me what you see in the error (exact message) and I’ll guide you."
        )

    try:
        model = _get_model()
        company_part = f"Company context: {company}." if company else "No specific company context."
        prompt = f"""You are an interview coach helping a candidate during a live mock interview.

{company_part}

User message: {message}

Reply with a concise, actionable answer (2-6 bullet points max) and include an example if helpful.
Do not mention policies or quota. Keep it short."""
        response = model.generate_content(prompt)
        return (response.text or "").strip() or "Got it. Tell me a bit more."
    except Exception:
        return (
            "I’m Help. Here are quick coaching tips:\n"
            "- If it’s a technical question: mention the approach, key concepts, and a small example.\n"
            "- If it’s behavioral: use STAR (Situation, Task, Action, Result).\n"
            "- Keep answers structured and end with what you learned.\n"
            "Ask me what the question is asking and I’ll guide your next response."
        )
