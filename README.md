# AI Interview Preparation Platform

Full-stack AI-driven interview preparation platform with voice interaction, webcam, and real-time AI evaluation.

## Tech Stack

- **Backend**: Django + Django REST Framework
- **Database**: MongoDB
- **Frontend**: React + TypeScript (Vite)
- **AI**: Google Gemini API
- **APIs**: Web Speech API (Speech-to-Text, Text-to-Speech), Webcam (getUserMedia)

## Features

- 🔐 **Auth**: Registration, Login, Email OTP verification, JWT
- 🎥 **Webcam**: Real-time preview for face-to-face simulation
- 🎤 **Voice**: Speech-to-Text for answers, Text-to-Speech for questions
- 🤖 **AI Mock Interview**: Company-specific questions (TCS, Accenture, L&T, Infosys, Wipro)
- 📊 **Evaluation**: Per-answer scores, feedback, suggestions, improved answers
- 📈 **Report**: Overall score, strengths, weaknesses, recommended topics

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # Add your GEMINI_API_KEY
python manage.py runserver
```

Backend: http://127.0.0.1:8000

### 2. MongoDB

Ensure MongoDB is running locally or update `MONGODB_URI` in `.env` for Atlas/remote.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

### 4. Environment

In `backend/.env`:

- `SECRET_KEY` - Django secret
- `MONGODB_URI` - e.g. `mongodb://localhost:27017`
- `GEMINI_API_KEY` - Get from [Google AI Studio](https://makersuite.google.com/app/apikey)
- `INTERVIEW_TIME_LIMIT_SECONDS` - interview timer duration (default `300` seconds)

OTP email delivery:

- Set `SEND_EMAIL=true` to send OTP to the entered email using SMTP
- If `SEND_EMAIL=false`, OTP is printed to the backend console (dev mode)

SMTP vars (when `SEND_EMAIL=true`):
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`, `SMTP_USE_SSL`

## Project Structure

```
backend/
├── config/          # Django settings
├── users/           # Auth (register, login, OTP)
├── interviews/      # Interview flow, Gemini integration
├── core/            # DB, security, Gemini service
frontend/
├── src/
│   ├── components/  # WebcamPreview, etc.
│   ├── context/     # AuthContext
│   ├── hooks/       # useSpeechRecognition, useSpeechSynthesis
│   ├── pages/       # Login, Register, Dashboard, Interview, Report
│   └── services/    # API client
```

## API Overview

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/users/register/` | POST | Register + send OTP |
| `/api/users/verify-otp/` | POST | Verify OTP, get tokens |
| `/api/users/login/` | POST | Login |
| `/api/users/resend-otp/` | POST | Resend OTP |
| `/api/interviews/companies/` | GET | List companies |
| `/api/interviews/start/` | POST | Start interview |
| `/api/interviews/:id/` | GET | Get interview + current question |
| `/api/interviews/:id/submit/` | POST | Submit answer |
| `/api/interviews/:id/report/` | GET | Final report |

## Security

- JWT access + refresh tokens
- Passwords hashed using Django password hashers
- API keys in environment variables
- Input validation on all endpoints
