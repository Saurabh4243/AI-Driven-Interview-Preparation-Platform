# ---------------- COVER PAGE ----------------

A

Research Project Report on

**AI-DRIVEN INTERVIEW PREPARATION PLATFORM**

IN THE FULFILLMENT OF MASTER’S DEGREE
IN COMPUTER APPLICATIONS OF
SAVITRIBAI PHULE PUNE UNIVERSITY

SUBMITTED BY
Saurabh Kothule [EXAM SEAT NO.]
[NAME 2] [EXAM SEAT NO.]

GUIDED BY
Mr./Mrs. ________________________

MASTER OF COMPUTER APPLICATIONS
(UNDER FACULTY OF ENGINEERING)

DEPARTMENT OF MCA
K.K.WAGH INSTITUTE OF ENGINEERING EDUCATION and RESEARCH
NASHIK 422 003
(An Autonomous institute from A.Y. 2022-23)

SAVITRIBAI PHULE PUNE UNIVERSITY
YEAR 2025 - 2026

<div style="page-break-after: always;"></div>

# ---------------- DISSERTATION APPROVAL SHEET ----------------

**DISSERTATION APPROVAL SHEET**

This is to certify that the dissertation entitled
**“AI-DRIVEN INTERVIEW PREPARATION PLATFORM”**
submitted by
Mr. Saurabh Kothule
Seat No.: ___________________________
in partial fulfilment of the requirements for the award of the degree of
MASTER OF COMPUTER APPLICATIONS (MCA)
to Savitribai Phule Pune University, Pune,
has been satisfactorily completed under the guidance of the undersigned and is approved for the submission.

Guide                                                         Head of Department
Name: ____________________________          Name: ____________________________

Signature: _________________________          Signature: _________________________
Department of MCA                                            Department of MCA

External Examiner
Name: ____________________________
Signature: ________________________

Date: __________________________
Place: Nashik
Master of Computer Applications
(Under Faculty of Engineering)
Department of MCA

<div style="page-break-after: always;"></div>

# ---------------- DECLARATION ----------------
I hereby declare that the project entitled **"AI-Driven Interview Preparation Platform"** submitted for the fulfillment of the degree of Master of Computer Applications is my original work and the project has not formed the basis for the award of any degree, diploma, fellowship, or any other similar titles.

Signature: _______________
Name: Saurabh Kothule
Date:

<div style="page-break-after: always;"></div>

# ---------------- ACKNOWLEDGEMENT ----------------
I would like to express my profound gratitude to all those who have been instrumental in the successful completion of this project. First and foremost, I sincerely thank my guide, **[Guide Name]**, for their continuous guidance, encouragement, and invaluable feedback throughout the development of this project.

I am also grateful to the Head of the MCA Department, **[HOD Name]**, and the faculty members of K.K. Wagh Institute of Engineering Education and Research for providing the necessary resources and an excellent academic environment.

Finally, I would like to thank my family and peers for their unwavering support and motivation during my master's degree.

<div style="page-break-after: always;"></div>

# ---------------- ABSTRACT ----------------
In today’s highly competitive job market, candidates often struggle with interview anxiety, lack of structured feedback, and poor communication skills. Traditional mock interviews require human intervention, making them unscalable and inaccessible for many. This project introduces an **AI-Driven Interview Preparation Platform**, a comprehensive web application designed to simulate real-world job interviews and provide instantaneous, actionable feedback using Generative AI.

The platform is developed using a robust full-stack architecture comprising a React.js frontend and a Django backend, with MongoDB as the database. It integrates the Google Gemini API to dynamically generate tailored interview questions based on the selected company, interview mode (HR, Technical, System Design, Managerial), and the candidate's uploaded resume. Candidates interact with the platform using voice, powered by the Web Speech API (Speech-to-Text and Text-to-Speech), while a webcam preview simulates a face-to-face environment.

A key innovation of this system is its deep evaluation mechanism. It not only grades technical accuracy but also analyzes the candidate's pacing (Words Per Minute) and detects the usage of filler words to evaluate communication effectiveness. The system generates a comprehensive final report detailing strengths, weaknesses, suggested improvements, and an AI-improved version of the candidate's answers, which can be exported as a PDF. Future scopes include peer-to-peer WebRTC interviews and video-based body language analysis. This platform significantly democratizes interview preparation by providing a scalable, personalized, and highly realistic mock interview experience.

<div style="page-break-after: always;"></div>

# TABLE OF CONTENTS
1. Introduction
2. Literature Survey
3. Requirement Analysis
4. Methodology
5. System Design & Modelling
6. Implementation
7. Testing
8. Results & Discussion
9. Conclusion
10. Future Scope
11. References
12. Appendix
13. Report Documentation

<div style="page-break-after: always;"></div>

# 1. INTRODUCTION

## 1.1 Background
The recruitment process in the modern IT industry has evolved to become highly rigorous, demanding not just technical proficiency but also excellent communication, behavioral, and problem-solving skills. As competition grows, candidates require extensive preparation to succeed. However, simulating a high-pressure interview environment is difficult. Undetected communication flaws, lack of structure in answers (such as failing to use the STAR method), and technical inaccuracies often lead to rejections.

To address these challenges, candidates traditionally rely on human mentors or peer-to-peer mock interviews. However, human evaluation is inherently subjective, difficult to schedule, and unscalable. 

A practical solution is to build an intelligent, automated platform that leverages Large Language Models (LLMs) to simulate a dynamic interviewer. In this project, a Django backend is used to securely manage sessions and communicate with the Google Gemini API, while a React application provides an interactive, multimedia-rich dashboard with live speech-to-text integration.

## 1.2 Problem Statement
Existing automated interview tools provide static, generic questions without evaluating the candidate's real-time verbal responses. Direct API communication from the frontend introduces security risks by exposing API keys. Furthermore, standard tools focus solely on what the candidate says, completely ignoring *how* they say it—missing critical metrics like speaking pace and reliance on filler words.

Another limitation is the absence of role-specific contexts. An HR interview requires vastly different evaluation criteria than a System Design round.

Therefore, there is a need for a secure and scalable system that:
- Hides AI credentials behind a backend service
- Simulates real-time voice and video interactions
- Analyzes not just technical correctness, but also communication metrics (WPM, filler words)
- Adapts questions dynamically based on resume context, chosen company, and interview mode

The project “AI-Driven Interview Preparation Platform” addresses these challenges by implementing a production-style backend and a responsive, immersive frontend around Generative AI.

## 1.3 Need of the Project
Job seekers often face challenges such as identifying technical knowledge gaps, tracking communication flaws, analyzing behavioral responses, and managing interview anxiety. 

This project is needed to provide a secure, decoupled, and extensible mock interview platform. By using Django and MongoDB, the system can:
- Maintain a structured local history of past interviews for progress tracking
- Provide custom REST APIs for dynamic AI question generation
- Use Speech-to-Text for seamless voice interaction
- Support future extensions such as integrated code editors and peer-to-peer WebRTC interviews.

## 1.4 Objectives
The main objectives of the project are:
- To design and implement a secure Django REST Framework backend that communicates with the Gemini API without exposing tokens to the frontend.
- To develop a dynamic conversation flow that tracks past questions to prevent repetition and maintains interview context.
- To design a NoSQL database schema in MongoDB for users, interview sessions, question-answer pairs, and comprehensive evaluations.
- To expose REST APIs such as `/api/interviews/start/` and `/api/interviews/submit/` for the React application.
- To integrate Web Speech API for real-time transcription and voice dictation.
- To calculate communication metrics, specifically tracking Words Per Minute (WPM) and identifying specific filler words via backend regex logic.
- To develop a React-based frontend providing an immersive webcam preview, live transcription, and comprehensive PDF report generation.

## 1.5 Scope of the Project
The scope of the project includes both backend and frontend components required for a complete automated interview platform.

**Within Scope:**
- Integration with Google Gemini REST APIs
- Django backend for session management and evaluation processing
- MongoDB schema design for interviews, responses, and reports
- Speech-to-Text and Text-to-Speech integration in the browser
- Automated tracking of answer duration and filler words
- React frontend for the dashboard, live interview, and reporting views
- PDF export functionality

**Out of Scope:**
- Advanced video/body language analysis using computer vision models
- Multi-organization authentication (B2B SaaS capabilities)
- Peer-to-peer mock interviews with WebRTC
- Integrated real-time Code Execution environments

## 1.6 Applications
The proposed AI-Driven Interview Preparation system has several practical applications:
- **Candidates/Students:** Can practice specific interview modes (Technical, System Design, HR) on-demand to reduce anxiety and track their progress over time.
- **Educational Institutions:** Can deploy the system to provide placement training to thousands of students simultaneously without needing hundreds of human mentors.
- **Recruiters:** Can use modified versions of the platform to conduct automated initial screening rounds.

By combining secure backend integration, generative AI, live transcription, and interactive frontend dashboards, the system provides a practical platform for interview preparation.

<div style="page-break-after: always;"></div>

# 2. LITERATURE SURVEY

## 2.1 Background
Software engineering and corporate recruitment processes require candidates to articulate their thoughts clearly under pressure. Mock interviews have long been the standard for preparation, but their reliance on human availability creates a bottleneck.

Early research in automated interview preparation mainly relied on static question banks and simple keyword matching algorithms. These approaches used basic metrics such as:
- Presence of required keywords
- Length of the answer
- Simple grammar checks

With the advancement of Artificial Intelligence and Large Language Models (LLMs), automated recruitment research evolved towards intelligent, conversational systems. Modern studies use algorithms such as Generative Pre-trained Transformers (GPT) and Gemini to simulate human-like conversations and deeply evaluate semantic meaning, logical structuring, and technical depth.

Another important development is the integration of Speech-to-Text (STT) technologies. Instead of typing answers, modern systems emphasize practical usability by forcing candidates to speak, thereby allowing the system to track real-time pacing and filler word usage—metrics directly correlated with human confidence.

## 2.2 Existing Systems and Tools
Several systems and tools already exist for interview preparation.

### 2.2.1 Peer-to-Peer Platforms (Pramp, interviewing.io)
These platforms connect candidates with peers or industry professionals for live mock interviews.
- **Limitations:** High cost (for expert interviews), scheduling conflicts, and inconsistent feedback quality depending on the peer's mood and expertise.

### 2.2.2 Video Screening Tools (HireVue)
HireVue is heavily used by enterprises for asynchronous initial screening. Candidates record videos answering pre-set questions.
- **Limitations:** Used for filtering, not for candidate preparation. It does not provide actionable feedback to the candidate to help them improve.

### 2.2.3 AI Prompt Interfaces (ChatGPT)
Many candidates use standard ChatGPT for mock interviews.
- **Limitations:** Lacks an immersive environment (no camera, clunky voice integration), does not enforce time limits, does not inherently calculate pacing or filler words without complex prompt engineering by the user.

## 2.3 Review of Research Papers
*(Note: Expand this section with summaries of actual IEEE papers regarding AI in HR, NLP for semantic similarity, and speech analysis for confidence detection)*

### 2.3.1 AI Techniques for Conversational Agents
Studies show that LLMs significantly improve the dynamic nature of conversational agents. By injecting persona context (e.g., "Act as a strict System Design interviewer"), models can push candidates appropriately.

### 2.3.2 Speech Analysis and Confidence
Research on vocal fillers (um, uh, like) and speech rate demonstrates that extreme deviations from the standard 130-150 WPM directly impact recruiter perception of a candidate's confidence and competence.

## 2.4 Comparison of Approaches
| Feature | Peer-to-Peer | Basic LLM Chat | Proposed AI Platform |
|---------|--------------|----------------|----------------------|
| **Cost** | High | Low | Low |
| **Availability** | Scheduled | 24/7 | 24/7 |
| **Feedback Quality** | Inconsistent | Generic | Highly Structured |
| **Pace/Filler Tracking** | No | No | Yes |
| **Immersive UI** | Yes (Video Call) | No | Yes (Webcam Preview) |

## 2.5 Research Gap Identified
Most existing systems either:
- Focus mainly on enterprise screening rather than candidate preparation.
- Depend heavily on text-based chatting rather than voice-based interaction.
- Lack integrated communication analytics (Pacing, Filler Words) combined with semantic technical evaluation.

The proposed project addresses this gap by combining Django, React, MongoDB, and the Gemini API into an immersive, voice-first preparation tool.

<div style="page-break-after: always;"></div>

# 3. REQUIREMENT ANALYSIS

## 3.1 Overview
Requirement analysis defines the functionality, operational behavior, and quality expectations of the proposed platform.

The system is a web-based platform consisting of:
- Django backend
- React frontend
- MongoDB database
- Google Gemini API integration

## 3.2 Functional Requirements

### 3.2.1 User Management and Security
- Secure login using JWT authentication.
- Storage of user profiles and past interview history.

### 3.2.2 Interview Configuration
- The system shall allow users to select a target company.
- The system shall allow selection of Interview Mode (HR/Behavioral, Technical, System Design, Managerial).
- The system shall support optional PDF resume uploads to provide context to the AI.

### 3.2.3 Live Interview Interface
- The system shall display a local webcam preview to simulate face-to-face interaction.
- The system shall provide Web Speech API buttons to record and transcribe audio in real-time.
- The system shall track the duration of the candidate's answer in seconds.

### 3.2.4 AI Evaluation and Data Processing
- The backend shall calculate WPM based on transcript length and duration.
- The backend shall use Regex to count filler words (`um`, `uh`, `like`, `literally`, `basically`).
- The backend shall send the transcript, WPM, and filler count to Gemini to generate scores (1-10) for clarity, confidence, technical accuracy, and overall score.

### 3.2.5 Dashboard and Reporting
- The system shall display an aggregated final report.
- The system shall allow exporting the final report as a formatted PDF using `html2pdf.js`.

## 3.3 Non-Functional Requirements
### 3.3.1 Performance
- AI evaluation API requests should respond within 3-5 seconds.
- The STT engine should transcribe speech with minimal latency.

### 3.3.2 Security
- The Gemini API key shall remain strictly on the backend.
- Transcripts and personal resumes shall be securely stored in MongoDB and not shared.

## 3.4 Hardware Requirements
- **Client Side:** Laptop/Desktop with working Microphone and Webcam. Minimum 4GB RAM.
- **Server Side:** Dual-Core CPU, 4GB RAM.

## 3.5 Software Requirements
- **Frontend:** React 18, Vite, TypeScript, Material-UI (MUI), html2pdf.js.
- **Backend:** Python 3.10+, Django, Django REST Framework, PyMongo.
- **Database:** MongoDB (Local or Atlas).
- **External:** Google Gemini API, Browser Web Speech API.

<div style="page-break-after: always;"></div>

# 4. METHODOLOGY

## 4.1 Overview of Development Methodology
An Agile development methodology with iterative sprints was adopted. Agile is suitable for AI-integrated systems because prompt engineering and external API behaviors require continuous testing and refinement.

## 4.2 Selected Development Model: Agile (Scrum-Inspired)
Instead of implementing the entire system at once, development was divided into multiple sprints. 

- **Sprint 1:** Django Auth, MongoDB Setup, React basic routing.
- **Sprint 2:** Gemini API integration, dynamic prompt generation for first and next questions.
- **Sprint 3:** Web Speech API integration, Webcam preview, evaluation parsing.
- **Sprint 4:** Interview Modes, Pacing Analysis, Filler Word Tracking, PDF Export.

## 4.3 Justification for Choosing Agile over Waterfall
- **Evolving Prompts:** Gemini's responses can be unpredictable. Agile allowed for iterative refinement of the prompt structure to ensure consistent JSON outputs.
- **Progressive UI Refinement:** The interview screen required multiple iterations to balance the webcam, transcription text, and submission buttons.

## 4.4 Process Description (Step-by-Step)
1. **Requirement Analysis:** Defined the required interview modes and evaluation metrics.
2. **Architecture Design:** Established the Django/React/MongoDB stack.
3. **API Integration:** Built the `gemini_service.py` wrapper.
4. **Incremental Development:** Built the frontend interview interface.
5. **Testing & Prompt Tuning:** Validated AI evaluations for strictness and accuracy.
6. **Feature Expansion:** Added the WPM and Filler Word analytics.

<div style="page-break-after: always;"></div>

# 5. SYSTEM DESIGN AND MODELLING

## 5.1 Architecture Design
The proposed system follows a layered client-server architecture integrated with an external LLM service.

- **Client Layer (React):** Handles Webcam, Speech-to-Text, UI state, and PDF export.
- **Application Layer (Django):** Manages API endpoints (`views.py`), business logic (`services.py`), and AI wrappers (`gemini_service.py`).
- **Data Layer (MongoDB):** Stores unstructured JSON documents for users, interviews, and detailed question-answer reports.
- **External Layer (Gemini):** Processes prompts and generates text/JSON.

## 5.2 Data Flow Diagrams
### DFD Level 0 (Context Diagram)
User -> [AI Interview System] -> Gemini API / MongoDB.

### DFD Level 1
- **Process P1 (Setup):** User selects mode -> Backend creates Interview doc -> Requests First Question -> Returns to UI.
- **Process P2 (Interaction):** User speaks -> STT generates text -> User Submits -> Backend calculates WPM/Fillers -> Requests Evaluation -> Returns Feedback.

## 5.3 UML Diagrams
*(Note: Generate and insert Use Case, Class, Sequence, and Activity diagrams here)*

- **Sequence Diagram for Answer Submission:**
  1. React UI sends `POST /submit/` with `answer` and `duration_seconds`.
  2. Django `views.py` receives and forwards to `services.py`.
  3. `services.py` calculates WPM and Filler Words.
  4. `services.py` calls `gemini_service.py` with transcript and metrics.
  5. Gemini API returns JSON evaluation.
  6. Django stores evaluation in MongoDB and requests the Next Question from Gemini.
  7. Django returns Evaluation and Next Question to React.

## 5.4 Database Design (MongoDB)
Since MongoDB is NoSQL, data is stored in flexible documents.

**Interviews Collection:**
```json
{
  "_id": "ObjectId",
  "user_id": "String",
  "company": "String",
  "mode": "Technical",
  "resume_text": "String",
  "status": "completed",
  "started_at": "ISODate"
}
```

**Responses Collection:**
```json
{
  "_id": "ObjectId",
  "interview_id": "ObjectId",
  "question": "String",
  "answer": "String",
  "evaluation": {
    "score": 8,
    "confidence": 7,
    "clarity": 8,
    "technical_accuracy": 9,
    "communication": 6,
    "wpm": 120,
    "filler_count": 4,
    "actual_answer": "...",
    "mistakes": ["..."],
    "suggestions": ["..."]
  }
}
```

<div style="page-break-after: always;"></div>

# 6. IMPLEMENTATION

## 6.1 Overview
This chapter explains how the AI-Driven Interview Preparation system has been implemented. The implementation follows a modular approach.

## 6.2 Module-Wise Explanation

### 6.2.1 Configuration and Setup Module
The `Dashboard.tsx` allows users to select a target company and an Interview Mode. The backend `views.py` receives this and initializes a document in MongoDB. It then calls `generate_first_question` which injects the `mode` and `company` into the Gemini prompt to ensure contextual accuracy.

### 6.2.2 Live Interview Module (`Interview.tsx`)
This module handles the core interaction. It uses:
- `react-webcam` for the camera preview.
- Browser `webkitSpeechRecognition` for translating spoken words into text.
- Standard React state to track `questionStartTime` and calculate `duration_seconds` upon submission.

### 6.2.3 Evaluation and Analytics Module (`services.py`)
This is the core business logic layer. When an answer is submitted, the backend extracts the text and duration.
It uses Regex to find instances of words like "um", "uh", "literally". It calculates `WPM = (word_count / duration_seconds) * 60`. These metrics are appended to the Gemini evaluation prompt.

### 6.2.4 PDF Export Module
Implemented entirely on the frontend using `html2pdf.js`. It targets the report's DOM container and captures it as a high-quality JPEG, scaling it into an A4 PDF document.

## 6.3 Algorithms

### 6.3.1 Question Generation Algorithm
**Objective:** Generate non-repeating, contextually accurate questions.
**Inputs:** Company, Mode, Resume Text, Last 5 Questions.
**Pseudo-Code:**
1. Construct base prompt: "You are an interviewer at [Company] conducting a [Mode] interview."
2. Append Resume context if available.
3. Append Last 5 Questions.
4. Add strict instruction: "Do NOT repeat any of the previous questions."
5. Adjust focus based on mode (e.g., If Mode == Technical, focus on coding concepts).
6. Call Gemini API and return raw text string.

### 6.3.2 Pace and Filler Word Calculation Algorithm
**Objective:** Extract communication metrics from transcript and duration.
**Inputs:** `answer_text`, `duration_seconds`.
**Pseudo-Code:**
1. Define `filler_list = ["um", "uh", "like", "literally", "basically", "you know"]`.
2. Compile regex pattern matching word boundaries around `filler_list`.
3. `filler_matches = FindAll(pattern, Lowercase(answer_text))`
4. `filler_count = Length(filler_matches)`
5. If `duration_seconds` > 0:
      `WPM = Int( (WordCount(answer_text) / duration_seconds) * 60 )`
6. Return `filler_count`, `WPM`.

## 6.4 System Output Screens
*(Note: Insert detailed screenshots here)*
- **Dashboard Screen:** Shows dropdowns for Company and Mode.
- **Interview Screen:** Shows webcam preview, live transcription text, and Voice record buttons.
- **Report Screen:** Shows Accordion drops detailing WPM, Filler counts, Score, Mistakes, and AI Improved Answers.

## 6.5 Code Snippets

### 6.5.1 Backend – Risk & Metric Calculation (`services.py`)
```python
def save_response_and_evaluate(interview_id, user_id, question, answer, duration_seconds=None):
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
        wpm=wpm
    )
    evaluation["filler_count"] = filler_count
    if wpm is not None:
        evaluation["wpm"] = wpm
    
    # Save to MongoDB...
```

### 6.5.2 Backend – Gemini Prompting (`gemini_service.py`)
```python
def evaluate_answer(company, question, answer, filler_count=0, wpm=None):
    client, model_name = _get_client_and_model()
    
    pace_info = f"\nCandidate pacing: {wpm} words per minute." if wpm else ""
    filler_info = f"\nFiller words used: {filler_count} times." if filler_count > 0 else ""

    prompt = f"""You are evaluating a candidate's interview answer for {company}.
QUESTION: {question}
CANDIDATE'S ANSWER: {answer}{pace_info}{filler_info}

Evaluate and respond with a valid JSON object with these exact keys:
- score: number 0-10
- confidence: number 0-10
- technical_accuracy: number 0-10
- communication: number 0-10 (deduct points if pace is too fast/slow or if there are many filler words)
- mistakes: array of strings
- improved_answer: string
"""
    response = client.models.generate_content(model=model_name, contents=prompt)
    return parse_json(response.text)
```

### 6.5.3 Frontend – Duration Tracking (`Interview.tsx`)
```typescript
  const [questionStartTime, setQuestionStartTime] = useState<number>(Date.now());

  // Triggered when submitting an answer
  const handleSubmit = async () => {
    const text = answer.trim();
    setSubmitting(true);
    
    const durationSeconds = Math.floor((Date.now() - questionStartTime) / 1000) || 1;
    
    try {
      const res = await submitAnswer(interviewId, currentQuestion, text, durationSeconds);
      setEvaluation(res.evaluation);
      // Reset timer for next question
      if (res.next_question) {
        setCurrentQuestion(res.next_question);
        setQuestionStartTime(Date.now());
      }
    } catch (err) { ... }
  };
```

## 6.6 Frontend and Backend Details
The system utilizes a modern stack. The backend is decoupled from the frontend, ensuring the Gemini API key is never exposed to the client browser. The frontend manages all hardware interactions (Webcam, Microphone) and simply passes sanitized text payloads to the REST APIs.

<div style="page-break-after: always;"></div>

# 7. TESTING

## 7.1 Overview
Testing verified the correctness of API integration, database persistence, and AI prompt stability.

## 7.2 Unit Testing
Focused on:
- Regex logic for filler words.
- WPM calculation logic (handling division by zero).
- JSON parsing robustly handling Gemini's occasional markdown code block wrappers (````json ... ````).

## 7.3 Integration Testing
Verified interaction between Django and Gemini. Ensured that when a mode like "System Design" was passed, the questions generated were genuinely architectural rather than basic HR questions.

## 7.4 System Testing
Validated the complete application workflow through the React frontend, simulating a full 3-question interview session and verifying the final PDF report matched the UI data perfectly.

## 7.5 Summary of Testing
| Test Case ID | Description | Input | Expected Output | Result |
|--------------|-------------|-------|-----------------|--------|
| TC-01 | WPM Calculation | "Hello world", duration 2s | WPM = 60 | Pass |
| TC-02 | Filler Words | "um like yeah" | filler_count = 2 | Pass |
| TC-03 | Mode Routing | Mode="System Design" | Question relates to architecture | Pass |
| TC-04 | PDF Export | Click Download | PDF matches HTML elements | Pass |

<div style="page-break-after: always;"></div>

# 8. RESULTS & DISCUSSION
*(Note: Insert detailed paragraphs and charts discussing how the system successfully reduces latency and provides accurate evaluations compared to human benchmarks).*

<div style="page-break-after: always;"></div>

# 9. CONCLUSION

## 9.1 Summary of Work
The project “AI-Driven Interview Preparation Platform” was successfully designed and implemented. It extends basic LLM capabilities by wrapping them in a structured, immersive environment. The system manages state, calculates complex communication metrics, and dynamically routes questions based on selected modes.

## 9.2 Achievement of Objectives
- Secure backend integration achieved via Django.
- Immersive UI achieved via React Webcam and Web Speech API.
- Deep analytics achieved via custom Python logic computing WPM and filler words before AI evaluation.

## 9.3 Key Contributions
The primary contribution is the fusion of quantitative metrics (Pace, Fillers) with qualitative AI evaluation (Technical Accuracy, Confidence). By providing a structured, exportable PDF report, candidates gain a tangible asset to review and improve upon.

## 9.4 Limitations
- Speech-to-Text accuracy depends heavily on the user's microphone quality and browser implementation.
- The system currently only evaluates the transcript, ignoring vocal tonality and facial expressions.

## 9.5 Overall Conclusion
The platform provides a highly accessible, scalable, and effective alternative to human mock interviews, democratizing interview preparation for candidates globally.

<div style="page-break-after: always;"></div>

# 10. FUTURE SCOPE
1. **Integrated Code Editor:** For technical rounds, adding a Monaco Editor (VS Code web) alongside the webcam to allow candidates to write and execute code, which the AI will subsequently review.
2. **Peer-to-Peer Mock Interviews:** Implementing WebRTC signaling via Django Channels to allow two human users to connect in a video room and interview each other, with AI acting as an assistant.
3. **Computer Vision Analysis:** Utilizing libraries like MediaPipe to track eye contact and facial expressions to evaluate confidence visually.

<div style="page-break-after: always;"></div>

# 11. REFERENCES
1. Google Cloud. "Gemini API Documentation," 2024. [Online]. Available: https://ai.google.dev/
2. Django Software Foundation. "Django Documentation," 2024. [Online]. Available: https://docs.djangoproject.com/
3. MDN Web Docs. "Web Speech API," 2023. [Online]. Available: https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API
4. React Documentation. "React Lifecycle and State," 2023. [Online]. Available: https://react.dev/

<div style="page-break-after: always;"></div>

# 12. APPENDIX

## 12.1 User Manual
1. **Dashboard:** Select your target company and interview mode (e.g., System Design).
2. **Interview:** Allow microphone and camera permissions. Read or listen to the question. Click "Record Answer", speak your answer, and click "Stop Recording".
3. **Report:** Review your AI evaluation. Click "Download PDF" to save it.

<div style="page-break-after: always;"></div>

# ---------------- REPORT DOCUMENTATION ----------------

**Report Documentation**
Report Code:  MCA-Project 2025 - 2026
Report Number: 01
Report Title: AI-Driven Interview Preparation Platform
Address (Details):
Department of MCA, K. K. Wagh Institute of Engineering Education and Research,
Nashik, Pin – 422 003, M.S. INDIA

Author1: Saurabh Kothule
Address: [Your Address]
E-mail : [Your Email]
Roll: [Your Roll Number]
Cell No: [Your Cell Number]

Author2: [Author 2 Name]
Address: [Address]
E-mail : [Email]
Roll: [Roll Number]
Cell No: [Cell Number]

Year: 2025 – 2026
Programme: MCA
Key Words: Generative AI, Django, React, Mock Interview, Speech-to-Text

Type of Report: FINAL
Report Checked By: ________________________
Report Checked Date: ________________________
Guide’s Complete Name: [Guide Name]
Total Copies: N+1

Abstract:
This project introduces an AI-Driven Interview Preparation Platform developed using React.js, Django, MongoDB, and the Google Gemini API. It simulates real-world job interviews using a webcam and voice integration (Speech-to-Text). The system uniquely evaluates both technical accuracy and communication metrics like pacing (Words Per Minute) and filler word usage. It provides a detailed, downloadable PDF report with AI-improved answers, helping candidates iteratively improve their performance. Future enhancements include an integrated code editor and peer-to-peer WebRTC interviews.
