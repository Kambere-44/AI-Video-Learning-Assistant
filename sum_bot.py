import os
import io
import tempfile
import streamlit as st
from pydub import AudioSegment
from openai import OpenAI
from docx import Document
from reportlab.pdfgen import canvas


def run_summary_bot():

    st.header("📄 Summary Bot")

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    st.info("Large lectures may take a few minutes to process.")


    # -------------------------
    # Convert audio format
    # -------------------------
    def convert_to_supported_format(file):

        audio = AudioSegment.from_file(file)
        audio = audio.set_channels(1)
        audio = audio.set_frame_rate(16000)

        buffer = io.BytesIO()
        audio.export(buffer, format="mp3", bitrate="64k")
        buffer.seek(0)

        return buffer


    # -------------------------
    # Transcribe audio
    # -------------------------
    @st.cache_data(show_spinner=False)
    def transcribe_audio(file_bytes):

        file = convert_to_supported_format(file_bytes)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file.getvalue())
            temp_path = temp_file.name

        max_size = 25 * 1024 * 1024

        if os.path.getsize(temp_path) > max_size:
            os.remove(temp_path)
            return {"error": True, "message": "File exceeds 25MB limit"}

        try:

            with open(temp_path, "rb") as audio_file:

                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )

            return {"error": False, "text": transcript.text}

        except Exception as e:

            return {"error": True, "message": str(e)}

        finally:

            if os.path.exists(temp_path):
                os.remove(temp_path)


    # -------------------------
    # Split transcript into chunks
    # -------------------------
    def chunk_text(text, size=8000):

        chunks = []
        start = 0

        while start < len(text):
            end = start + size
            chunks.append(text[start:end])
            start = end

        return chunks


    # -------------------------
    # Generate Lecture Notes
    # -------------------------
    @st.cache_data(show_spinner=False)
    def summarize_text(text):

        chunks = chunk_text(text)

        summaries = []

        progress = st.progress(0)

        for i, chunk in enumerate(chunks):

            response = client.responses.create(
                model="gpt-5-mini",
                input=f"""
You are an AI teaching assistant.

Convert this lecture segment into structured notes.

Include:
- key concepts
- definitions
- explanations
- examples

Lecture Segment:
{chunk}
""",
                max_output_tokens=800
            )

            part = ""

            for item in response.output:
                if item.type == "message":
                    for content in item.content:
                        if content.type == "output_text":
                            part += content.text

            summaries.append(part)

            progress.progress((i + 1) / len(chunks))

        combined_notes = "\n\n".join(summaries)

        final = client.responses.create(
            model="gpt-5-mini",
            input=f"""
Combine these lecture notes into one structured lesson.

Ensure every section is complete and does not stop mid-sentence.

Organize using:

# Main Topic
# Key Concepts
# Definitions
# Detailed Explanation
# Examples
# Key Points for Students
# Student Questions
# References

Notes:
{combined_notes}
""",
            max_output_tokens=5000
        )

        final_notes = ""

        for item in final.output:
            if item.type == "message":
                for content in item.content:
                    if content.type == "output_text":
                        final_notes += content.text

        return final_notes


    # -------------------------
    # Create DOCX file
    # -------------------------
    def create_docx(text):

        document = Document()
        document.add_heading("Lecture Notes", level=1)

        for line in text.split("\n"):
            document.add_paragraph(line)

        file_path = "lecture_notes.docx"
        document.save(file_path)

        return file_path


    # -------------------------
    # Create PDF file
    # -------------------------
    def create_pdf(text):

        file_path = "lecture_notes.pdf"

        c = canvas.Canvas(file_path)

        y = 800

        for line in text.split("\n"):
            c.drawString(40, y, line)
            y -= 20

            if y < 40:
                c.showPage()
                y = 800

        c.save()

        return file_path


    # -------------------------
    # Streamlit UI
    # -------------------------
    st.subheader("Upload audio/video file to generate lecture notes")

    uploaded_file = st.file_uploader(
        "Choose audio/video file",
        type=["mp3", "wav", "mp4", "mov"]
    )


    if uploaded_file is not None:

        if st.button("Generate Lecture Notes"):

            with st.spinner("Transcribing lecture..."):

                result = transcribe_audio(uploaded_file)

            if result["error"]:

                st.error(result["message"])

            else:

                with st.spinner("Generating lecture notes..."):

                    notes = summarize_text(result["text"])

                st.session_state["notes"] = notes
                st.success("Lecture notes generated successfully")


    # -------------------------
    # Display notes
    # -------------------------
    if "notes" in st.session_state:

        notes = st.session_state["notes"]

        st.markdown("### 📚 Lecture Notes")

        st.markdown(notes)

        docx_file = create_docx(notes)
        pdf_file = create_pdf(notes)

        with open(docx_file, "rb") as file:
            st.download_button(
                label="Download as DOCX",
                data=file,
                file_name="lecture_notes.docx"
            )

        with open(pdf_file, "rb") as file:
            st.download_button(
                label="Download as PDF",
                data=file,
                file_name="lecture_notes.pdf"
            )