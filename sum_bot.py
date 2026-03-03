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

    openai.api_key = st.secrets["OPENAI_API_KEY"]

    # --------------------------------
    # HELPER FUNCTIONS
    # --------------------------------

    def convert_to_supported_format(file):
        audio = AudioSegment.from_file(file)

        # Convert to mono
        audio = audio.set_channels(1)

        # Lower sample rate
        audio = audio.set_frame_rate(16000)

        buffer = io.BytesIO()

        # Export compressed MP3 (64kbps)
        audio.export(buffer, format="mp3", bitrate="64k")

        buffer.seek(0)
        return buffer


    def transcribe_audio(file):
        file = convert_to_supported_format(file)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file.getvalue())
            temp_file_path = temp_file.name

        # 🔥 CHECK FILE SIZE (25MB LIMIT)
        max_size = 25 * 1024 * 1024  # 25MB in bytes
        file_size = os.path.getsize(temp_file_path)

        if file_size > max_size:
            os.remove(temp_file_path)
            return {
                "error": True,
                "message": "⚠️ File is too large to transcribe. Maximum allowed size is 25MB. Please upload a smaller file."
            }

        try:
            with open(temp_file_path, "rb") as audio_file:
                transcript = openai.Audio.transcribe(
                    "whisper-1",
                    audio_file
                )

            return {
                "error": False,
                "text": transcript["text"]
            }

        except Exception as e:
            return {
                "error": True,
                "message": f"Error in transcription: {str(e)}"
            }

        finally:
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)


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


    def summarize_text(text):
        try:
            # 🔥 Limit transcript size to prevent timeout
            text = text[:6000]

            response = openai.ChatCompletion.create(
                model="gpt-5-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": f"Provide a concise summary of the following text:\n\n{text}",
                    },
                ],
                max_tokens=200,
                text = text[:6000],
            )

            return response["choices"][0]["message"]["content"].strip()

        except Exception as e:
            return f"Error in summarizing text: {str(e)}"

    # --------------------------------
    # STREAMLIT UI
    # --------------------------------

    option = st.selectbox(
        "Choose input type",
        ("YouTube URL", "Upload audio/video file"),
    )

    if option == "YouTube URL":
        youtube_url = st.text_input("YouTube URL")

        if st.button("Generate Summary"):
            with st.spinner("Fetching transcript..."):
                transcript = get_transcript(youtube_url)

            if "Error" in transcript:
                st.error(transcript)
            else:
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
                    result = transcribe_audio(uploaded_file)

                if result["error"]:
                    st.error(result["message"])
                else:
                    with st.spinner("Generating summary..."):
                        summary = summarize_text(result["text"])

                    st.text_area("Summary", summary, height=250)