import os
import re
import io
import tempfile
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from pydub import AudioSegment
from openai import OpenAI


# --------------------------------
# MAIN FUNCTION FOR app.py
# --------------------------------
def run_doubt_bot():

    st.header("❓ Doubt Solving Bot")

    # Create OpenAI client (NEW SDK)
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    # --------------------------------
    # HELPER FUNCTIONS
    # --------------------------------

    def convert_to_supported_format(file):
        audio = AudioSegment.from_file(file)

        # Optional compression for safety
        audio = audio.set_channels(1)
        audio = audio.set_frame_rate(16000)

        buffer = io.BytesIO()
        audio.export(buffer, format="mp3", bitrate="64k")
        buffer.seek(0)
        return buffer


    def get_transcript(url):
        try:
            match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
            if match:
                video_id = match.group(1)
                transcript = YouTubeTranscriptApi.get_transcript(video_id)
                return " ".join([entry["text"] for entry in transcript])
            else:
                return "No video ID found in URL."
        except Exception as e:
            return f"Error: {str(e)}"


    def transcribe_audio(file):
        file = convert_to_supported_format(file)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file.getvalue())
            temp_file_path = temp_file.name

        # 25MB safety check
        max_size = 25 * 1024 * 1024
        if os.path.getsize(temp_file_path) > max_size:
            os.remove(temp_file_path)
            return "Error: File exceeds 25MB limit."

        try:
            with open(temp_file_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            return transcript.text

        except Exception as e:
            return f"Error in transcription: {str(e)}"

        finally:
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)


    def answer_question(transcript, question):

        try:
            transcript = transcript[:6000]  # prevent timeout

            response = client.responses.create(
                model="gpt-5-mini",
                input=f"""
    Using the following transcript as context,
    answer the question clearly and accurately.

    Transcript:
    {transcript}

    Question:
    {question}
    """,
                max_output_tokens=200,
            )

            # ✅ Safe extraction
            if response.output_text:
                return response.output_text
            else:
                return "No answer generated."

        except Exception as e:
            return f"Error in answering question: {str(e)}"

    # --------------------------------
    # STREAMLIT UI
    # --------------------------------

    option = st.selectbox(
        "Choose input type",
        ("YouTube URL", "Upload audio/video file"),
    )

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