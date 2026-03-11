import os
import io
import tempfile
import streamlit as st
from pydub import AudioSegment
from openai import OpenAI
from pptx import Presentation


def run_doubt_bot():

    st.header("❓ Doubt Solving Bot")
    st.info("Upload a lecture and ask questions or generate presentation slides.")

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])


    # -----------------------------
    # AUDIO CONVERSION
    # -----------------------------
    def convert_audio(file):

        audio = AudioSegment.from_file(file)
        audio = audio.set_channels(1)
        audio = audio.set_frame_rate(16000)

        buffer = io.BytesIO()
        audio.export(buffer, format="mp3", bitrate="64k")
        buffer.seek(0)

        return buffer


    # -----------------------------
    # TRANSCRIPTION
    # -----------------------------
    def transcribe(file):

        file = convert_audio(file)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file.getvalue())
            path = temp_file.name

        try:

            with open(path, "rb") as audio_file:

                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )

            return transcript.text

        finally:
            if os.path.exists(path):
                os.remove(path)


    # -----------------------------
    # QUESTION ANSWERER
    # -----------------------------
    def answer_question(transcript, question):

        transcript = transcript[:120000]

        response = client.responses.create(
            model="gpt-5-mini",
            input=f"""
You are an expert networking instructor helping explain a lecture.

Provide a detailed teaching explanation using the lecture transcript.

Structure the response using:

## Lesson Overview
## Key Concepts
## Detailed Explanation
## Real-world Examples
## Important Definitions
## Practical Applications
## Key Takeaways

Transcript:
{transcript}

Teacher Question:
{question}
""",
            max_output_tokens=6000
        )

        answer = ""

        for item in response.output:
            if item.type == "message":
                for c in item.content:
                    if c.type == "output_text":
                        answer += c.text

        return answer


    # -----------------------------
    # GENERATE SLIDE OUTLINE
    # -----------------------------
    def generate_slide_outline(transcript, topic):

        transcript = transcript[:120000]

        response = client.responses.create(
            model="gpt-5-mini",
            input=f"""
Create a detailed lecture presentation outline.

Topic: {topic}

For each slide include:

Slide Title
Bullet Points
Short Speaker Notes

Transcript:
{transcript}
""",
            max_output_tokens=6000
        )

        outline = ""

        for item in response.output:
            if item.type == "message":
                for c in item.content:
                    if c.type == "output_text":
                        outline += c.text

        return outline


    # -----------------------------
    # CREATE POWERPOINT
    # -----------------------------
    def create_ppt(slide_outline):

        prs = Presentation()

        slides = slide_outline.split("\n\n")

        for slide in slides:

            if slide.strip() == "":
                continue

            parts = slide.split("\n")

            title = parts[0]

            slide_layout = prs.slide_layouts[1]
            slide_obj = prs.slides.add_slide(slide_layout)

            slide_obj.shapes.title.text = title

            body = slide_obj.placeholders[1]
            body.text = "\n".join(parts[1:])

        file = "generated_slides.pptx"
        prs.save(file)

        return file


    # -----------------------------
    # UI
    # -----------------------------
    st.subheader("Upload lecture audio/video")

    uploaded_file = st.file_uploader(
        "Choose audio/video file",
        type=["mp3", "mp4", "wav"]
    )


    if uploaded_file is not None:

        if st.button("Transcribe Lecture"):

            with st.spinner("Transcribing lecture..."):

                transcript = transcribe(uploaded_file)

            st.session_state["transcript"] = transcript
            st.success("Lecture transcribed successfully")


    # -----------------------------
    # AFTER TRANSCRIPTION
    # -----------------------------
    if "transcript" in st.session_state:

        transcript = st.session_state["transcript"]

        st.download_button(
            "Download Transcript",
            transcript,
            file_name="lecture_transcript.txt"
        )

        st.divider()

        # -----------------------------
        # QUESTION SECTION
        # -----------------------------
        st.subheader("Ask a question about the lecture")

        question = st.text_input("Enter your question")

        if st.button("Get Answer"):

            if question.strip() == "":
                st.warning("Please enter a question.")
            else:

                with st.spinner("Generating answer..."):

                    answer = answer_question(transcript, question)

                st.session_state["answer"] = answer


        if "answer" in st.session_state:

            st.markdown("### Answer")
            st.markdown(st.session_state["answer"])


        st.divider()


        # -----------------------------
        # SLIDES SECTION
        # -----------------------------
        st.subheader("Generate presentation")

        topic = st.text_input("Presentation topic")

        if st.button("Generate Slide Outline"):

            if topic.strip() == "":
                st.warning("Please enter a topic for the slides.")
            else:

                with st.spinner("Generating slide outline..."):

                    outline = generate_slide_outline(transcript, topic)

                st.session_state["slides"] = outline


        if "slides" in st.session_state:

            st.markdown("### Slide Outline")
            st.markdown(st.session_state["slides"])

            ppt_file = create_ppt(st.session_state["slides"])

            with open(ppt_file, "rb") as f:

                st.download_button(
                    label="Download PowerPoint",
                    data=f,
                    file_name="AI_lecture_slides.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                )