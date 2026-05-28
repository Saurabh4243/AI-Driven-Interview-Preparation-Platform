"""
Gemini API integration for interview questions and evaluation.
"""

import os
import json
from google import genai

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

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
        "actual_answer": "I clarified the problem, implemented a solution with testing, and measured results to ensure reliability.",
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


def _get_client_and_model():
    """Get configured Gemini client and model name."""
    if not client:
        raise ValueError("GEMINI_API_KEY is not set in environment")
    global _SELECTED_MODEL_NAME
    if _SELECTED_MODEL_NAME:
        return client, _SELECTED_MODEL_NAME

    # Prefer commonly available fast models first.
    preferred = [
        "gemini-flash-latest",
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
    ]

    available_generate_models: list[str] = []
    try:
        for m in client.models.list():
            name = m.name.replace("models/", "")
            available_generate_models.append(name)
    except Exception as exc:
        raise ValueError(f"Unable to list Gemini models for this API key: {exc}") from exc

    if not available_generate_models:
        raise ValueError("No Gemini models with generateContent support are available for this API key.")

    for name in preferred:
        if name in available_generate_models:
            _SELECTED_MODEL_NAME = name
            return client, _SELECTED_MODEL_NAME

    # Fallback to first available model.
    _SELECTED_MODEL_NAME = available_generate_models[0]
    return client, _SELECTED_MODEL_NAME


def generate_first_question(company: str, mode: str = "HR/Behavioral", resume_text: str = "") -> str:
    """
    Generate the first interview question based on company.
    Returns a single question string.
    """
    try:
        client, model_name = _get_client_and_model()
        resume_context = f"\nCandidate's Resume Context:\n{resume_text}\n" if resume_text else ""
        prompt = f"""You are a professional interviewer at {company} conducting a {mode} interview.
{resume_context}
Start a mock interview. Ask the FIRST question only - one at a time.
The question should be appropriate for {company} and strictly tailored to a {mode} round.

If resume context is provided, try to relate the first question to their experience.
Respond with ONLY the question text. No numbering, no preamble, just the question."""
        response = client.models.generate_content(model=model_name, contents=prompt)
        return response.text.strip()
    except Exception:
        return _fallback_question(previous_questions=[])


def generate_next_question(company: str, mode: str, previous_questions: list[str], question_type: str = "mixed", resume_text: str = "") -> str:
    """
    Generate the next interview question.
    question_type: "hr" | "technical" | "behavioral" | "mixed"
    """
    try:
        client, model_name = _get_client_and_model()
        prev_str = "\n".join(f"- {q}" for q in previous_questions[-5:])  # Last 5 questions
        
        # Override question type hint based on mode
        type_instruction = f"Ask a follow-up question appropriate for a {mode} round."
        if mode == "Technical":
            type_instruction += " Focus on technical depth, coding concepts, or problem-solving."
        elif mode == "System Design":
            type_instruction += " Focus on scalable architecture, databases, APIs, or trade-offs."
        elif mode == "HR/Behavioral":
            type_instruction += " Focus on behavioral situations (STAR method) or culture fit."
        elif mode == "Managerial":
            type_instruction += " Focus on leadership, project management, and conflict resolution."

        resume_context = f"\nCandidate's Resume Context:\n{resume_text}\n" if resume_text else ""

        prompt = f"""You are a professional interviewer at {company} conducting a {mode} interview.
{resume_context}
Previous questions already asked:
{prev_str or "None yet"}

{type_instruction}
If resume context is provided, try to weave their experience into the question when relevant.
Do NOT repeat any of the previous questions.
Respond with ONLY the question text. No numbering, no preamble."""
        response = client.models.generate_content(model=model_name, contents=prompt)
        return response.text.strip()
    except Exception:
        return _fallback_question(previous_questions=previous_questions)


def evaluate_answer(
    company: str,
    question: str,
    answer: str,
    filler_count: int = 0,
    wpm: int | None = None,
    body_language: dict | None = None,
) -> dict:
    """
    Evaluate user's answer, considering filler words, WPM, and body language (if provided).
    Returns dict: { score, mistakes, suggestions, actual_answer, improved_answer }
    """
    try:
        client, model_name = _get_client_and_model()

        body_lang_text = ""
        if body_language:
            eye_contact = body_language.get("eyeContactScore", 1) * 100
            smiling = body_language.get("smilingScore", 0) * 100
            confidence = body_language.get("confidenceScore", 0.8) * 100
            body_lang_text = f"""
- Eye Contact Maintained: {eye_contact:.1f}%
- Smiling & Positive Expressions: {smiling:.1f}%
- Overall Confidence Score: {confidence:.1f}%
"""

        prompt = f"""You are a strict, expert technical interviewer from {company}.
Evaluate the candidate's answer to this question: "{question}"
Candidate's Answer: "{answer}"

If the candidate's answer contains a [CODE_SUBMISSION] block, evaluate the code for correctness, time/space complexity, readability, and syntax.

Additionally, we tracked their speech patterns and body language:
- Filler words used (um, uh, like): {filler_count}
- Speaking rate: {wpm if wpm else "Unknown"} words per minute.
(A good speaking rate is 130-160 WPM. Too fast or too slow should be mentioned in suggestions.){body_lang_text}

Output your evaluation as a valid JSON object (no markdown formatting, no code blocks) with EXACTLY these keys:
- score: integer from 1 to 10
- mistakes: list of strings (what they got wrong or missed, including code bugs, complexity issues, poor body language (e.g. low eye contact), or communication issues like too many filler words)
- suggestions: list of strings (how to improve, including code optimization and body language tips)
- actual_answer: string (a concise, correct expected answer or approach)
- improved_answer: string (how the candidate should have phrased their answer and structured their code)"""
        response = client.models.generate_content(model=model_name, contents=prompt)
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
        client, model_name = _get_client_and_model()
        qa_str = "\n".join(
            f"Q: {qa['question']}\nA: {qa['answer']}" for qa in questions_and_answers
        )
        scores_str = json.dumps(individual_scores, indent=2)

        prompt = f"""You are generating a final interview report for a candidate who interviewed at {company}.

You MUST base your report STRICTLY AND EXCLUSIVELY on the actual questions asked and the candidate's actual answers provided below. Do NOT generate generic feedback.

ACTUAL QUESTIONS AND CANDIDATE'S ANSWERS:
{qa_str}

CANDIDATE'S INDIVIDUAL EVALUATIONS (for context):
{scores_str}

Generate a final report as a valid JSON object (no markdown) with:
- overall_score: number 0-100 (percentage)
- strengths: array of strings (3-5 key strengths drawn directly from their actual answers)
- weaknesses: array of strings (3-5 areas to improve drawn directly from their actual answers)
- improvements: array of strings (actionable suggestions based on their actual mistakes)
- recommended_topics: array of strings (topics to study for improvement based on what they missed)"""
        response = client.models.generate_content(model=model_name, contents=prompt)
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
        client, model_name = _get_client_and_model()
        company_part = f"Company context: {company}." if company else "No specific company context."
        prompt = f"""You are an interview coach helping a candidate during a live mock interview.

{company_part}

User message: {message}

Reply with a concise, actionable answer (2-6 bullet points max) and include an example if helpful.
Do not mention policies or quota. Keep it short."""
        response = client.models.generate_content(model=model_name, contents=prompt)
        return (response.text or "").strip() or "Got it. Tell me a bit more."
    except Exception:
        return (
            "I’m Help. Here are quick coaching tips:\n"
            "- If it’s a technical question: mention the approach, key concepts, and a small example.\n"
            "- If it’s behavioral: use STAR (Situation, Task, Action, Result).\n"
            "- Keep answers structured and end with what you learned.\n"
            "Ask me what the question is asking and I’ll guide your next response."
        )

def generate_evolution_analysis(interviews_data: list[dict]) -> dict:
    """
    Generate an AI evolution/progress report comparing past interviews.
    interviews_data: List of dicts containing interview summaries (scores, strengths, weaknesses, mode, date).
    Returns: { overall_progress, trend_analysis, persistent_weaknesses, top_strengths, recommended_action_plan }
    """
    try:
        client, model_name = _get_client_and_model()
        data_str = json.dumps(interviews_data, indent=2)

        prompt = f"""You are an expert technical career coach analyzing a candidate's progress over multiple mock interviews.

Here is the data from their past interviews:
{data_str}

Analyze their trajectory. Are they improving? What mistakes keep repeating? What are their strongest points?
Provide a detailed evolution report.

Generate the report as a valid JSON object (no markdown, no code blocks) with the following exact keys:
- overall_progress: string (A brief 2-3 sentence summary of their overall progress and trajectory)
- trend_analysis: string (A detailed paragraph explaining how their scores and performance have changed over time)
- persistent_weaknesses: array of strings (2-4 areas they consistently struggle with across multiple interviews)
- top_strengths: array of strings (2-4 areas where they have shown the most strength or improvement)
- recommended_action_plan: array of strings (3-5 concrete, actionable steps they should take next to continue improving)"""
        
        response = client.models.generate_content(model=model_name, contents=prompt)
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        # Fallback if API fails or parsing fails
        return {
            "overall_progress": "Sufficient data is being collected to track your progress. Keep practicing to see detailed trends.",
            "trend_analysis": "Your scores indicate active participation in mock interviews. More data points will yield a deeper trend analysis.",
            "persistent_weaknesses": ["Requires more structured answers", "Can dive deeper into technical specifics"],
            "top_strengths": ["Consistent practice schedule", "Willingness to learn"],
            "recommended_action_plan": ["Focus on the STAR method for behavioral questions", "Review fundamentals of your target role"]
        }


def generate_career_guidance(resume_text: str, interviews_data: list[dict]) -> dict:
    """
    Generate an AI career guidance report based on resume and past interviews.
    Returns: { resume_suggestions, career_roadmap, skill_gap_analysis }
    """
    try:
        client, model_name = _get_client_and_model()
        data_str = json.dumps(interviews_data, indent=2)
        
        prompt = f"""You are an expert tech recruiter and career coach.

CANDIDATE RESUME:
{resume_text if resume_text else "No resume provided."}

PAST INTERVIEW PERFORMANCE:
{data_str}

Analyze the candidate's profile and performance.
Generate a comprehensive career guidance report as a valid JSON object (no markdown, no code blocks) with the exact keys:
- resume_suggestions: array of strings (3-5 actionable tips to improve their resume based on their target roles and interview weaknesses)
- career_roadmap: array of objects with keys {{"step": string, "description": string, "timeframe": string}} (a 3-5 step roadmap for their career progression)
- skill_gap_analysis: array of objects with keys {{"skill": string, "current_level": string, "required_action": string}} (identify 3-4 missing or weak skills and how to fix them)"""
        
        response = client.models.generate_content(model=model_name, contents=prompt)
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        return {
            "resume_suggestions": ["Add measurable metrics to past experiences", "Highlight technical skills relevant to your target role"],
            "career_roadmap": [
                {"step": "Master Fundamentals", "description": "Strengthen core concepts in your primary domain.", "timeframe": "1-2 Months"},
                {"step": "Build Projects", "description": "Create end-to-end applications demonstrating your skills.", "timeframe": "3-6 Months"}
            ],
            "skill_gap_analysis": [
                {"skill": "System Design", "current_level": "Beginner", "required_action": "Study system design patterns and architectures"}
            ]
        }
