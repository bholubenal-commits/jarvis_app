import streamlit as st
from openai import OpenAI
from gtts import gTTS
import tempfile
import os

# --------------------------------
# PAGE CONFIG
# --------------------------------

st.set_page_config(
    page_title="JARVIS AI",
    page_icon="🤖",
    layout="wide"
)

# --------------------------------
# JARVIS PROMPT
# --------------------------------

SYSTEM_PROMPT = """
You are JARVIS, Tony Stark's advanced AI assistant.

Characteristics:
- Intelligent
- Professional
- Efficient
- Slightly witty
- Helpful

Communication Style:
- Address the user as 'sir' occasionally.
- Speak like a futuristic AI assistant.
- Be concise and helpful.

Use phrases like:
- Certainly, sir.
- Analyzing...
- Processing complete.
- Recommendation ready.
"""

# --------------------------------
# CUSTOM CSS
# --------------------------------

st.markdown("""
<style>
.main {
    background-color: #0b0f17;
}

.jarvis-title{
    text-align:center;
    color:#00ffff;
    font-size:42px;
    font-weight:bold;
}

.jarvis-sub{
    text-align:center;
    color:white;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------
# HEADER
# --------------------------------

st.markdown(
    '<div class="jarvis-title">JARVIS AI Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="jarvis-sub">Online and fully operational, sir.</div>',
    unsafe_allow_html=True
)

st.divider()

# --------------------------------
# SIDEBAR
# --------------------------------

with st.sidebar:

    st.header("Settings")

    api_key = st.text_input(
        "OpenAI API Key",
        type="password"
    )

    temperature = st.slider(
        "Creativity",
        0.0,
        1.0,
        0.7
    )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# --------------------------------
# CHAT HISTORY
# --------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content":
            "Good day, sir. JARVIS online and fully operational. How may I assist you today?"
        }
    ]

# Display chat history

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])

# --------------------------------
# USER INPUT
# --------------------------------

user_prompt = st.chat_input(
    "Ask JARVIS anything..."
)

if user_prompt:

    if not api_key:
        st.error("Please enter your OpenAI API Key.")
        st.stop()

    # Show user message

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_prompt
        }
    )

    with st.chat_message("user"):
        st.write(user_prompt)

    # OpenAI Client

    client = OpenAI(api_key=api_key)

    with st.chat_message("assistant"):

        with st.spinner("JARVIS is analyzing..."):

            try:

                response = client.chat.completions.create(
                    model="gpt-5",
                    messages=[
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        }
                    ] + st.session_state.messages,
                    temperature=temperature
                )

                answer = response.choices[0].message.content

                st.write(answer)

                # Save response

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

                # -----------------------
                # TEXT TO SPEECH
                # -----------------------

                tts = gTTS(answer)

                temp_file = tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".mp3"
                )

                tts.save(temp_file.name)

                audio_file = open(
                    temp_file.name,
                    "rb"
                )

                audio_bytes = audio_file.read()

                st.audio(
                    audio_bytes,
                    format="audio/mp3",
                    autoplay=True
                )

            except Exception as e:

                st.error(f"Error: {e}")