
---
title: AI Video Learning Assistant
emoji: 🎥
colorFrom: blue
colorTo: purple
sdk: streamlit
sdk_version: "1.15.2"
python_version: "3.10"
app_file: app.py
pinned: false
---

# 🎓 AI Video Learning Assistant

An AI-powered study assistant that helps students learn from recorded lectures.

The system can:

• Summarize lecture audio or video files
• Answer questions about lecture content
• Generate multiple-choice quizzes for revision
• Support uploaded audio and video files

Built with Streamlit + OpenAI Whisper + GPT models.

🚀 Features
📄 Summary Bot

Upload a lecture recording and the AI will generate a short summary of the content.

❓ Doubt Solving Bot

Students can ask questions about the lecture, and the AI answers using the transcript as context.

📝 Quiz Generator

Automatically generates multiple-choice questions (MCQs) to help students test their understanding.

📂 Supported File Types

The system supports uploaded media files:

MP3

WAV

MP4

MOV

The audio is transcribed using OpenAI Whisper, then processed by AI to generate summaries, answers, and quizzes.

⚙️ Installation

Clone the repository:

git clone https://https://github.com/Kambere-44/AI-Video-Learning-Assistant.git
cd AI-Video-Learning-Assistant

Install dependencies:

pip install -r requirements.txt

Run the Streamlit app:

streamlit run app.py
🔑 Environment Setup

Create a Streamlit secrets file:

.streamlit/secrets.toml

OPENAI_API_KEY="your_api_key_here"
🧠 Tech Stack

Streamlit
OpenAI GPT models
OpenAI Whisper
Pydub
FFmpeg

🎯 Use Cases

• Students summarizing lecture recordings
• Revision and exam preparation
• AI-powered learning tools
• Educational platforms

📜 License

This project is for educational and research purposes.
=======
# AI-Video-Learning-Assistant
AI Teaching Assistant that summarizes lectures, answers questions, generates slides, and creates quizzes from audio/video lectures.
