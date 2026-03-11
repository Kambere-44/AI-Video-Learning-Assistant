import os
import io
import tempfile
import streamlit as st
from pydub import AudioSegment
from openai import OpenAI


def run_quiz_bot():

    st.header("📝 Quiz Generator")
    st.info("Upload a lecture and generate a quiz for students.")

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])


    # ------------------------------------
    # AUDIO CONVERSION
    # ------------------------------------
    def convert_to_supported_format(file):

        audio = AudioSegment.from_file(file)
        audio = audio.set_channels(1)
        audio = audio.set_frame_rate(16000)

        buffer = io.BytesIO()
        audio.export(buffer, format="mp3", bitrate="64k")
        buffer.seek(0)

        return buffer


    # ------------------------------------
    # TRANSCRIPTION
    # ------------------------------------
    def transcribe_audio(file):

        file = convert_to_supported_format(file)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file.getvalue())
            temp_path = temp_file.name

        try:

            with open(temp_path, "rb") as audio_file:

                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                )

            return transcript.text

        finally:

            if os.path.exists(temp_path):
                os.remove(temp_path)


    # ------------------------------------
    # QUIZ GENERATION
    # ------------------------------------
    def generate_quiz_questions(text, num_questions):

        text = text[:80000]

        response = client.responses.create(
            model="gpt-5-mini",
            input=f"""
You are a teacher creating a quiz.

Generate {num_questions} multiple-choice questions from the lecture.

Rules:
- Each question must have 4 answer options.
- Only ONE option must be correct.
- Mark the correct answer with *.
- Do NOT use the word "Wrong".
- Incorrect answers must be believable distractors.

Format exactly like this:

Question text
a) *Correct answer
b) Incorrect option
c) Incorrect option
d) Incorrect option

Lecture Text:
{text}
""",
            max_output_tokens=2000,
        )

        quiz_text = ""

        for item in response.output:
            if item.type == "message":
                for content in item.content:
                    if content.type == "output_text":
                        quiz_text += content.text

        return quiz_text


    # ------------------------------------
    # PARSE QUIZ QUESTIONS
    # ------------------------------------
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

            for line in lines[1:]:

                if ")" in line:

                    choice = line.split(")", 1)[1].strip()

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

    if "submitted" not in st.session_state:
        st.session_state.submitted = False


    # ------------------------------------
    # UI
    # ------------------------------------
    uploaded_file = st.file_uploader(
        "Upload lecture audio/video",
        type=["mp3", "wav", "mp4", "mov"],
    )

    num_questions = st.slider(
        "Number of quiz questions",
        5,
        20,
        10,
    )


    if uploaded_file and st.button("Generate Quiz"):

        with st.spinner("Transcribing lecture..."):

            transcript_text = transcribe_audio(uploaded_file)

        with st.spinner("Generating quiz questions..."):

            quiz_text = generate_quiz_questions(
                transcript_text,
                num_questions,
            )

        st.session_state.questions = parse_quiz_questions(quiz_text)

        st.session_state.generated = True
        st.session_state.submitted = False


    # ------------------------------------
    # DISPLAY QUIZ
    # ------------------------------------
    if st.session_state.generated:

        st.subheader("Quiz Questions")

        answers = {}

        for i, q in enumerate(st.session_state.questions):

            st.write(f"### {q['question']}")

            answers[i] = st.radio(
                "Choose one:",
                q["choices"],
                key=f"q{i}",
                label_visibility="collapsed"
            )


        if st.button("Submit Quiz"):

            score = 0

            for i, q in enumerate(st.session_state.questions):

                if answers[i] == q["correct_answer"]:
                    score += 1

            st.session_state.submitted = True
            st.success(f"You scored {score} / {len(st.session_state.questions)}")

            st.markdown("### Correct Answers")

            for i, q in enumerate(st.session_state.questions):
                st.write(f"{i+1}. {q['correct_answer']}")