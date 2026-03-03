import os
import io
import re
import logging
import warnings
import tempfile
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from pydub import AudioSegment
import openai

# ----------------------------
# MAIN FUNCTION FOR APP.PY
# ----------------------------

def run_summary_bot():

    st.header("📄 Summary Bot")

    # Get API key from Hugging Face Secrets
    openai.api_key = st.secrets["OPENAI_API_KEY"]

    # ----------------------------
    # HELPER FUNCTIONS
    # ----------------------------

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
            temp_file_path = temp_file.name

        # 🔥 Size check
        if os.path.getsize(temp_file_path) > 25 * 1024 * 1024:
            os.remove(temp_file_path)
            return "Error: File exceeds 25MB limit. Please upload a smaller file (max 25MB)."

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
            if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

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

    def summarize_text(text):
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": f"Provide a concise summary of the following text:\n\n{text}",
                    },
                ],
                max_tokens=200,
            )

            return response["choices"][0]["message"]["content"].strip()

        except Exception as e:
            return f"Error in summarizing text: {str(e)}"

    # ----------------------------
    # STREAMLIT UI
    # ----------------------------

    option = st.selectbox(
        "Choose input type",
        ("YouTube URL", "Upload audio/video file"),
    )

    if option == "YouTube URL":
        youtube_url = st.text_input(
            "YouTube URL",
            placeholder="Enter YouTube URL here...",
        )

        if st.button("Generate Summary"):
            with st.spinner("Fetching transcript..."):
                transcript = get_transcript(youtube_url)

            with st.spinner("Generating summary..."):
                summary = summarize_text(transcript)

            st.text_area("Summary", summary, height=250)

    elif option == "Upload audio/video file":
        uploaded_file = st.file_uploader(
            "Choose audio/video file",
            type=["mp3", "wav", "mp4", "mov"],
        )

        if uploaded_file is not None:
            if st.button("Generate Summary"):
                with st.spinner("Transcribing audio..."):
                    transcript_text = transcribe_audio(uploaded_file)

                with st.spinner("Generating summary..."):
                    summary = summarize_text(transcript_text)

                st.text_area("Summary", summary, height=250)