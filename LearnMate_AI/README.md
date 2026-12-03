# LearnMate AI Tutor – Groq fallback fix

## Files in this package
- `app.py` – Streamlit application with Groq output capped at 700 tokens per request.
- `learnmate_core.py` – required helper module used by `app.py`.
- `requirements.txt` – Python dependencies.

## Install
1. Copy `app.py`, `learnmate_core.py`, and `requirements.txt` into your existing `LearnMate_AI` project folder and replace those three files.
2. Keep your existing `.env` file unchanged. Do not overwrite it.
3. From that folder, run:
   `python -m pip install -r requirements.txt`
4. Start the app:
   `python -m streamlit run app.py`

Gemini's 403 message means the Google project is not eligible for Gemini API free tier. The app will try Groq as backup. Groq output is capped at 700 tokens per request to address the reported 1,000 OTPM request limit. This does not bypass separate Groq account quota/rate limits.

