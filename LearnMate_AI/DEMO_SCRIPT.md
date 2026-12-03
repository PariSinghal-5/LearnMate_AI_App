# LearnMate AI — 2-minute demo script

## 1. Introduction (15 seconds)
"Hello, this is LearnMate AI, a learning companion built with Python and Streamlit. It helps students study a topic, create notes and flashcards, and practise with quizzes."

## 2. Problem and solution (20 seconds)
"Students often need explanations, revision material, and quick practice in one place. LearnMate brings these tools into one simple interface."

## 3. Feature walkthrough (55 seconds)
- Select a subject, topic, learning level, and language.
- Open Learn to generate a study plan and video search suggestions.
- Generate topic notes; show that notes can be edited, saved, and downloaded.
- Open Quiz Practice and generate a quiz. Submit answers and show score plus explanations.
- Open Saved quiz progress to show persisted attempts.
- If demonstrating offline mode, intentionally run without API keys and choose one of the supported offline topics. Point out the explicit OFFLINE label; do not describe it as live AI.

## 4. Architecture (20 seconds)
"The Streamlit interface calls a Python provider layer. Gemini is the primary model. If it fails, Groq is tried as a backup. Gemini retries temporary server errors. SQLite stores notes, uploaded-file metadata, and quiz attempts. A small curated offline bank is used only for selected topics when live AI is unavailable."

## 5. Closing (10 seconds)
"The project is designed as a local prototype. API keys stay in a local environment file, which is excluded from Git. Thank you."

## Recording reminders

- Use a test account/API key and avoid showing `.env` or provider dashboards containing keys.
- Wait for live API responses before recording the result.
- If a provider quota is exhausted, demonstrate the clearly labelled offline mode instead.
- Capture real screenshots from the running app; do not use mock screenshots as proof of live API operation.
