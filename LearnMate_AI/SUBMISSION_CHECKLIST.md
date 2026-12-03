# Submission checklist

## Before pushing to GitHub

- [ ] Confirm `.env` is local only and is not staged.
- [ ] Confirm `.gitignore` is present.
- [ ] Add your own screenshots from the running app to `screenshots/`.
- [ ] Run `python -m unittest discover -s tests -v`.
- [ ] Run `python -m py_compile app.py learnmate_core.py`.
- [ ] Install requirements in a clean virtual environment.
- [ ] Start with `streamlit run app.py`.
- [ ] Test Gemini primary with your private key.
- [ ] Test Groq fallback by temporarily using a test setup where Gemini is unavailable; do not publish keys.
- [ ] Test both providers unavailable and confirm offline content is labelled.
- [ ] Submit a quiz and confirm it appears under Saved quiz progress.
- [ ] Check the app after restarting it; SQLite data should remain for a local run.

## Important limitations to disclose

- Automated tests mock provider calls; they do not validate real keys, provider quotas, model availability, or live network behaviour.
- Offline notes and quizzes cover only Python Functions, Python Loops, Mathematics Algebra, and Computer Science Computer Basics.
- Video files are stored and playable; this app does not automatically transcribe or analyse video.
- This is a local prototype without user accounts or multi-user data isolation. Cloud deployment needs persistent storage and access controls.

## Suggested schedule

- Dec 2: finish code and GitHub files.
- Dec 3: run local API tests, capture screenshots, and rehearse.
- Dec 4: final demo and submission.
