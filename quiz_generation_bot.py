import os
import io
import re
import tempfile
import warnings
import streamlit as st
import openai
from youtube_transcript_api import YouTubeTranscriptApi
from pydub import AudioSegment


# ------------------------------------
# MAIN FUNCTION FOR app.py
# ------------------------------------
def run_quiz_bot():

    st.header("📝 Quiz Generator")

    # Hugging Face Secret
    openai.api_key = st.secrets["OPENAI_API_KEY"]

    # ------------------------------------
    # HELPERS
    # ------------------------------------

    def convert_to_supported_format(file):
        audio = AudioSegment.from_file(file)
        buffer = io.BytesIO()
        audio.export(buffer, format="wav")
        buffer.seek(0)
        return buffer

    def transcribe_audio(file):
        file = convert_to_supported_format(file)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_file.write(file.getvalue())
            temp_path = temp_file.name

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with open(temp_path, "rb") as audio_file:
                    transcript = openai.Audio.transcribe(
                        "whisper-1",
                        audio_file,
                    )
            return transcript["text"]
        except Exception as e:
            return f"Error in transcription: {str(e)}"
        finally:
            os.remove(temp_path)

    def get_transcript(url):
        try:
            match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
            if not match:
                return "Error: Invalid YouTube URL"

            video_id = match.group(1)
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            return " ".join([t["text"] for t in transcript])

        except Exception as e:
            return str(e)

    def summarize_text(text):
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Summarize the text."},
                {"role": "user", "content": text},
            ],
            max_tokens=200,
        )
        return response["choices"][0]["message"]["content"].strip()

    def generate_quiz_questions(text):
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": """
Generate 10 multiple choice questions.
Each must have exactly ONE correct answer marked with *.

Format:

1. Question
a) *Correct answer
b) Wrong
c) Wrong
d) Wrong
""",
                },
                {"role": "user", "content": text},
            ],
            max_tokens=1500,
        )

        return response["choices"][0]["message"]["content"]

    def parse_quiz_questions(quiz_text):
        questions = []
        blocks = quiz_text.split("\n\n")

        for block in blocks:
            lines = block.strip().split("\n")
            if len(lines) < 5:
                continue

            question = lines[0]
            choices = []
            correct_answer = None

            for line in lines[1:5]:
                if ") " in line:
                    choice = line.split(") ", 1)[1]
                    if choice.startswith("*"):
                        correct_answer = choice[1:]
                        choices.append(correct_answer)
                    else:
                        choices.append(choice)

            if correct_answer:
                questions.append(
                    {
                        "question": question,
                        "choices": choices,
                        "correct_answer": correct_answer,
                    }
                )

        return questions

    # ------------------------------------
    # SESSION STATE
    # ------------------------------------

    if "questions" not in st.session_state:
        st.session_state.questions = []

    if "generated" not in st.session_state:
        st.session_state.generated = False

    # ------------------------------------
    # INPUT OPTIONS
    # ------------------------------------

    option = st.selectbox(
        "Choose input type",
        ("YouTube URL", "Upload audio/video file"),
    )

    transcript_text = ""

    if option == "YouTube URL":
        url = st.text_input("Enter YouTube URL")

        if st.button("Generate Quiz"):
            with st.spinner("Fetching transcript..."):
                transcript_text = get_transcript(url)

            if "Error" not in transcript_text:
                quiz_text = generate_quiz_questions(transcript_text)
                st.session_state.questions = parse_quiz_questions(quiz_text)
                st.session_state.generated = True

    elif option == "Upload audio/video file":
        uploaded_file = st.file_uploader(
            "Upload media file",
            type=["mp3", "wav", "mp4", "mov"],
        )

        if uploaded_file and st.button("Generate Quiz"):
            with st.spinner("Transcribing audio..."):
                transcript_text = transcribe_audio(uploaded_file)

            if "Error" not in transcript_text:
                quiz_text = generate_quiz_questions(transcript_text)
                st.session_state.questions = parse_quiz_questions(quiz_text)
                st.session_state.generated = True

    # ------------------------------------
    # DISPLAY QUIZ
    # ------------------------------------

    if st.session_state.generated:

        st.subheader("Quiz Questions")

        score = 0

        for i, q in enumerate(st.session_state.questions):
            st.write(f"### {q['question']}")

            answer = st.radio(
                "Select answer:",
                q["choices"],
                key=f"q{i}",
            )

            if answer == q["correct_answer"]:
                score += 1

        if st.button("Submit Quiz"):
            st.success(
                f"You scored {score} / {len(st.session_state.questions)}"
            )