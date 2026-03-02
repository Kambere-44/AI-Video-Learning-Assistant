import streamlit as st

st.set_page_config(
    page_title="AI Teaching Assistant",
    layout="wide"
)

st.title("🎥 AI Video Learning Assistant")
st.markdown("Learn from YouTube videos or uploaded lectures using AI")

menu = st.sidebar.selectbox(
    "Choose Assistant",
    ["Summary Bot", "Doubt Solver", "Quiz Generator"]
)

if menu == "Summary Bot":
    from sum_bot import run_summary_bot
    run_summary_bot()

elif menu == "Doubt Solver":
    from doubt_bot import run_doubt_bot
    run_doubt_bot()

elif menu == "Quiz Generator":
    from quiz_generation_bot import run_quiz_bot
    run_quiz_bot()