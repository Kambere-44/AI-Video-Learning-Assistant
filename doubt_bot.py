import os
import re
import io
import tempfile
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from pydub import AudioSegment
import openai


# --------------------------------
# MAIN FUNCTION FOR app.py
# --------------------------------
def run_doubt_bot():

    st.header("❓ Doubt Solving Bot")

    # Get API key from Hugging Face secrets
    openai.api_key = st.secrets["OPENAI_API_KEY"]

    # --------------------------------
    # HELPER FUNCTIONS
    # --------------------------------

    def convert_to_supported_format(file):
        audio = AudioSegment.from_file(file)
        buffer = io.BytesIO()
        audio.export(buffer, format="mp3")
        buffer.seek(0)
        return buffer

    def get_transcript(url):
        try:
            match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
            if match:
                video_id = match.group(1)
                transcript = YouTubeTranscriptApi.get_transcript(video_id)
                transcript_text = " ".join(
                    [entry["text"] for entry in transcript]
                )
                return transcript_text
            else:
                return "No video ID found in URL."
        except Exception as e:
            return f"Error: {str(e)}"

    def transcribe_audio(file):
        file = convert_to_supported_format(file)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file.getvalue())
            temp_file_path = temp_file.name

        try:
            with open(temp_file_path, "rb") as audio_file:
                transcript = openai.Audio.transcribe(
                    "whisper-1",
                    audio_file
                )
            return transcript["text"]
        except Exception as e:
            return f"Error in transcription: {str(e)}"
        finally:
            os.remove(temp_file_path)

    def answer_question(transcript, question):
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": f"""
Using the following transcript as context,
answer the question clearly and accurately.

Transcript:
{transcript}

Question:
{question}
""",
                    },
                ],
                max_tokens=200,
            )

            return response["choices"][0]["message"]["content"].strip()

        except Exception as e:
            return f"Error in answering question: {str(e)}"

    # --------------------------------
    # STREAMLIT UI
    # --------------------------------

    option = st.selectbox(
        "Choose input type",
        ("YouTube URL", "Upload audio/video file"),
    )

    transcript = None

    if option == "YouTube URL":
        youtube_url = st.text_input(
            "YouTube URL",
            placeholder="Enter YouTube URL here...",
        )

        if st.button("Load Transcript"):
            with st.spinner("Fetching transcript..."):
                transcript = get_transcript(youtube_url)

            if "Error" in transcript:
                st.error(transcript)
            else:
                st.success("Transcript loaded successfully.")
                st.session_state["transcript"] = transcript

    elif option == "Upload audio/video file":
        uploaded_file = st.file_uploader(
            "Choose audio/video file",
            type=["mp3", "mp4", "wav"],
        )

        if uploaded_file is not None:
            if st.button("Transcribe File"):
                with st.spinner("Transcribing audio..."):
                    transcript = transcribe_audio(uploaded_file)

                if "Error" in transcript:
                    st.error(transcript)
                else:
                    st.success("File transcribed successfully.")
                    st.session_state["transcript"] = transcript

    # --------------------------------
    # QUESTION SECTION
    # --------------------------------

    if "transcript" in st.session_state:
        question = st.text_input("Ask a question about the content")

        if st.button("Get Answer"):
            with st.spinner("Generating answer..."):
                answer = answer_question(
                    st.session_state["transcript"],
                    question,
                )

            st.markdown("### Answer")
            st.write(answer)