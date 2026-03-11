
---

# 🎥 AI Video Learning Assistant

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Framework](https://img.shields.io/badge/Framework-Streamlit-red)
![License](https://img.shields.io/badge/License-MIT-green)
![AI](https://img.shields.io/badge/AI-Powered-purple)

An **AI-powered teaching assistant** that helps students learn from recorded lectures by automatically generating:

• Lecture summaries
• Answers to student questions
• Multiple-choice quizzes for revision

The system processes **audio or video lectures**, converts speech to text using **OpenAI Whisper**, and uses **GPT** to analyze and generate educational content.

---

# 📌 Project Overview

Many students struggle to review long lectures or recorded lessons. This project provides an **AI learning assistant** that converts lecture recordings into structured study materials.

The assistant can:

• Extract key points from lectures
• Answer questions about lecture content
• Generate quizzes for exam preparation
• Support multiple media formats

---

# 📷 Application Preview

### 📄 Lecture Summary

![Lecture Summary](screenshots/summary.png)

### ❓ Doubt Solving Bot

![Doubt Bot](screenshots/doubt.png)

### 📝 Quiz Generator

![Quiz Generator](screenshots/quiz.png)

These features help transform long lecture recordings into **interactive study material**.

---

# 🚀 Features

### 📄 Lecture Summarization

Upload a lecture recording and the AI generates a **concise summary** highlighting the key ideas.

### ❓ Doubt Solving Bot

Students can ask questions about the lecture, and the AI responds using the **lecture transcript as context**.

### 📝 Quiz Generation

Automatically generates **multiple-choice questions (MCQs)** to help students test their understanding.

### 📂 Media Upload Support

Supports multiple lecture formats including:

• MP3
• WAV
• MP4
• MOV

The system extracts audio, transcribes it, and analyzes the lecture content.

---

# 🧠 How It Works

The system follows this AI pipeline:

```
Upload Lecture
       ↓
Audio Extraction
       ↓
Speech-to-Text (Whisper)
       ↓
Transcript Processing
       ↓
AI Analysis (GPT)
       ↓
Summary | Q&A | Quiz Generation
```

# 🏗 System Architecture

```
User Uploads Lecture
        │
        ▼
Streamlit Interface
        │
        ▼
Audio Processing (Pydub + FFmpeg)
        │
        ▼
Speech-to-Text (Whisper)
        │
        ▼
Transcript Processing
        │
        ▼
LLM Processing (GPT)
        │
        ▼
 ┌───────────────┬───────────────┬───────────────┐
 │               │               │
 ▼               ▼               ▼
Summary Bot   Doubt Bot     Quiz Generator
```

---

# 🛠 Tech Stack

Frontend
• Streamlit

AI Models
• OpenAI Whisper
• GPT

Audio Processing
• Pydub
• FFmpeg

Programming Language
• Python

---

# ⚙️ Installation

### 1️⃣ Clone the Repository

```
git clone https://github.com/Kambere-44/AI-Video-Learning-Assistant.git
cd AI-Video-Learning-Assistant
```

### 2️⃣ Install Dependencies

```
pip install -r requirements.txt
```

### 3️⃣ Configure Environment Variables

Create the following file:

```
.streamlit/secrets.toml
```

Add your API key:

```
OPENAI_API_KEY="your_api_key_here"
```

---

# ▶️ Run the Application

Start the Streamlit server:

```
streamlit run app.py
```

The application will be available at:

```
http://localhost:8501
```

---

# 📊 Example Use Cases

• Students summarizing recorded lectures
• Online course platforms
• Exam revision and study preparation
• AI-powered tutoring systems

---

# 📂 Project Structure

```
AI-Video-Learning-Assistant
│
├── app.py
├── sum_bot.py
├── doubt_bot.py
├── quiz_generation_bot.py
├── requirements.txt
├── packages.txt
├── README.md
└── screenshots
    ├── summary.png
    ├── doubt.png
    └── quiz.png
```

---

# 🔒 License

This project is licensed under the **MIT License**.

---

# 👨‍💻 Author

**Mark Kambere**
Software Developer | AI & Health Tech Enthusiast

GitHub
[https://github.com/Kambere-44](https://github.com/Kambere-44)

---

# ⭐ Support the Project

If you find this project useful:

⭐ Star the repository
🍴 Fork it
🤝 Contribute improvements

---

✅ This version will make your repo look **much more professional**, especially because:

• screenshots appear directly in the README
• clean section structure
• proper project description
• clear installation instructions

---

## 🌐 Live Demo
```
https://ai-video-learning-assistant.streamlit.app
```

---


