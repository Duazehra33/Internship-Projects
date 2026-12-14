# 🎙️ Voice Assistant Web App

A Flask + Web Speech API voice assistant. Speak or type commands; get spoken responses.

## Features
- ✅ Voice capture in the browser (Web Speech API — no PyAudio)
- ✅ Greeting on "hello"
- ✅ Time & date responses
- ✅ Web search (opens Google)
- ✅ Open common sites (YouTube, Gmail, GitHub, Wikipedia, …)
- ✅ Graceful error handling (mic denied, unrecognized speech, API failures)
- ⭐ Advanced: intent classifier, weather API, email (SMTP), smart-home simulation, command logs

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # edit with your keys
python app.py