# 🎓 LearnMate AI – Your Personal AI-Powered Study Assistant

LearnMate AI is an interactive AI-powered learning platform built with Python and Streamlit. It helps students understand concepts, create study notes, practice quizzes, interact with an AI tutor, organize study materials, and discover useful learning resources.

The application uses **Google Gemini as the primary AI provider and Groq as a backup provider**, with limited offline learning support for selected Python topics.

## 🚀 Live Demo

**Try LearnMate AI here:**

[https://learnmateaiapp-bscnfxljcbziprx3ylmvrq.streamlit.app/](https://learnmateaiapp-bscnfxljcbziprx3ylmvrq.streamlit.app/)

## ✨ Features

### 1. 📚 AI Study Plan Generator
- Generate structured study plans based on subject and topic.
- Get learning objectives and step-by-step study activities.
- Includes estimated study time, practice activities, and self-assessment.
- AI-powered plan generation.

### 2. 📝 AI Topic Notes
- Generate detailed notes for selected subjects and topics.
- Includes important concepts, definitions, examples, and explanations.
- Highlights common mistakes and provides quick revision summaries.
- Automatically saves generated notes.
- Limited offline reference notes are available for supported Python topics.

### 3. 🤖 AI Tutor
- Interact with an AI tutor through text-based conversations.
- Get explanations based on your selected subject, topic, and difficulty level.
- Supports English and Hindi learning preferences.
- Maintains recent conversation context.
- Clear tutor chat whenever needed.

### 4. 🎙️ Voice Interaction
- Convert voice input into text using Groq Whisper.
- Review and edit transcribed text before sending it.
- Listen to AI tutor responses using browser-based speech synthesis.
- Voice transcription requires a Groq API key.

### 5. 🧠 AI Flashcards
- Generate 10 question-and-answer flashcards from saved notes.
- Review concepts using interactive expandable flashcards.
- Useful for revision and self-learning.

### 6. 📝 Quiz Practice
- Generate 5-question multiple-choice quizzes using AI.
- Each question contains four answer options.
- Get instant scoring and explanations.
- View correct answers and review mistakes.
- Track quiz performance and attempt history.
- Offline practice quizzes are available for selected Python topics.

### 7. 📂 My Learning Space
- Create and edit personal study notes.
- Save and delete notes.
- Download notes as text files.
- View notes in a formatted reading interface.
- Generate AI flashcards from saved notes.

### 8. 📁 My Files
- Upload study materials in supported formats:
  - PDF
  - PPTX
  - JPG / JPEG
  - PNG
  - MP4
  - MOV
  - WEBM
- Maximum upload size: 25 MB per file.
- Preview images and play supported video files.
- Extract text from PDF and PowerPoint presentations.
- Generate AI-powered study guides from supported files.
- Ask follow-up questions about analyzed files.
- Download or delete uploaded files.

### 9. 🌐 Web Resource Search
- Search for useful study resources using Olostep API.
- Find relevant learning materials based on subject and topic.
- Display up to five resource results with titles, descriptions, and links.

### 10. 📊 Student Dashboard
- View saved notes count.
- Track quiz attempts.
- Monitor uploaded study files.
- View average quiz scores.
- Reset saved notes and quiz attempts.

## 🛠️ Technology Stack

| Technology | Usage |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| SQLite | Local database |
| Google Gemini | Primary AI provider |
| Groq | Backup AI provider |
| Groq Whisper | Voice transcription |
| Olostep API | Web resource search |
| python-dotenv | Environment variable management |
| pypdf | PDF text extraction |
| python-pptx | PowerPoint text extraction |
| Browser Speech Synthesis | Spoken AI tutor responses |

## 📦 Installation and Setup

Follow these steps to run LearnMate AI locally.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate to the project folder:

```bash
cd LearnMate-AI
```

Replace the repository URL with your actual GitHub repository URL.

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API Keys

Create a `.env` file in the root directory of the project.

Add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
OLOSTEP_API_KEY=your_olostep_api_key
```

**Important:** Replace the placeholder values with your actual API keys.

- Gemini API key: Required for Gemini-powered features.
- Groq API key: Used for backup AI responses and voice transcription.
- Olostep API key: Required for web resource search.

You can configure the AI providers independently. The application attempts Gemini first and Groq as a backup when both are configured.

Never upload your `.env` file or expose API keys on GitHub.

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## ☁️ Streamlit Cloud Deployment

LearnMate AI can be deployed using Streamlit Community Cloud.

1. Push your project files to a GitHub repository.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select your repository.
5. Choose `app.py` as the main application file.
6. Add your API keys under the application's **Secrets** settings.

Example Streamlit Secrets configuration:

```toml
GEMINI_API_KEY = "your_gemini_api_key"
GROQ_API_KEY = "your_groq_api_key"
OLOSTEP_API_KEY = "your_olostep_api_key"
```

7. Deploy the application.

## 📂 Project Structure

The main files confirmed in the project include:

```text
LearnMate-AI/
│
├── app.py
├── learnmate_core.py
├── requirements.txt
├── .env
├── .gitignore
│
├── data/
│   └── learnmate.db
│
└── uploads/
```

The `data/` and `uploads/` directories are created by the application when needed. The `.env` file is for local development and should not be committed to GitHub.

## 📴 Offline Support

LearnMate AI includes limited offline learning functionality.

Currently supported offline topics:

- Python Functions
- Python Loops

Offline functionality includes:
- Reference notes.
- Practice multiple-choice questions.
- Quiz scoring and explanations.

These offline materials are clearly distinguished from AI-generated content.

Other AI-powered features require a working AI provider and appropriate API configuration.

## ⚠️ Current Limitations

- AI features depend on external API availability, configured API keys, and provider usage limits.
- API usage may be subject to free-tier quotas or charges.
- Offline learning material is currently limited to selected Python topics.
- PDF text extraction supports the first 20 pages.
- PowerPoint text extraction supports the first 30 slides.
- Text extraction is limited to 18,000 characters.
- Scanned PDFs without selectable text are not automatically processed using OCR.
- Video files can be uploaded and played, but automatic video analysis is not currently supported.
- Notes, uploaded files, and quiz history use local SQLite and filesystem storage. On Streamlit Cloud, local data may not persist across app restarts or redeployments.

## 🔒 Privacy and API Security

- API keys are loaded through environment variables or Streamlit Secrets.
- API keys should never be committed to a public repository.
- Uploaded files and learning data are stored in the application's local storage.
- Use `.gitignore` to exclude `.env`, database files, and private user data from GitHub.

## 🔮 Future Improvements

Potential future enhancements include:

- OCR support for scanned PDF documents.
- Automatic video content analysis.
- Persistent cloud database and file storage.
- More offline learning topics.
- Additional learning languages.
- Improved student progress tracking.
- More interactive learning activities.

## 👩‍💻 Author

**LearnMate AI**

An AI-powered study assistant designed to make learning more interactive, accessible, and organized.

## ⭐ Support

If you find LearnMate AI useful, consider giving the project a ⭐ on GitHub!

---

**LearnMate AI – Learn Smarter, Practice Better, Grow Faster! 🎓**
