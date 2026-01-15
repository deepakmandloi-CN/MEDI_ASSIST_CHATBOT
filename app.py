# app.py
import streamlit as st
from datetime import datetime
from model_client import generate_with_ollama
from safety import check_crisis, emergency_message
from prompts import build_prompt
from voice_module import voice_to_text, speak_text

st.set_page_config(page_title="MedAssist — Local Medical Assistant", layout="centered")
st.title("MedAssist — Local Medical Information Assistant")
st.markdown("""
**Important:** This assistant provides **medical information and triage guidance only**.  
It is *not* a substitute for a medical professional. In emergencies or if you have severe symptoms, call local emergency services immediately.
""")

# Sidebar settings
st.sidebar.header("Settings")
ollama_url = st.sidebar.text_input("Ollama API URL", value="http://localhost:11434/api/generate")
model_name = st.sidebar.text_input("Model name", value="llama3")
max_tokens = st.sidebar.slider("Max tokens", 128, 2048, 512)
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.2)

# Session state
if "conversation" not in st.session_state:
    st.session_state.conversation = []  # list of dicts: {"role":"user"/"assistant","text":...,"time":...}

# Input mode
mode = st.radio("Input mode", ["Text", "Voice"], index=0)

if mode == "Text":
    user_input = st.text_area("Describe your symptoms, concerns, or questions about health here:", height=180)
    send = st.button("Send")
else:
    st.markdown("Press 'Record' and speak. Keep message short (15s).")
    if st.button("Record (Voice)"):
        with st.spinner("Recording..."):
            text = voice_to_text(timeout=15)
        if not text:
            st.error("Could not understand audio. Try again.")
            send = False
            user_input = ""
        else:
            st.success("Transcribed: " + text)
            user_input = text
            send = st.button("Send transcribed message")

# Display conversation history
st.markdown("### Conversation")
for turn in st.session_state.conversation[-10:]:
    if turn["role"] == "user":
        st.markdown(f"**You ({turn['time']}):** {turn['text']}")
    else:
        st.markdown(f"**MedAssist ({turn['time']}):** {turn['text']}")

# Handle sending
if 'send' in locals() and send:
    if not user_input or user_input.strip() == "":
        st.error("Please enter a message.")
    else:
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        st.session_state.conversation.append({"role": "user", "text": user_input, "time": timestamp})

        # Safety check (crisis)
        crisis, info = check_crisis(user_input)
        if crisis:
            em = emergency_message()
            st.warning(em)
            st.session_state.conversation.append({"role": "assistant", "text": em, "time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")})
        else:
            # Build prompt and call model
            prompt = build_prompt(st.session_state.conversation, user_input)
            with st.spinner("Generating response from local model..."):
                # call generate_with_ollama (you can pass ollama_url via parameter by modifying function if you like)
                res = generate_with_ollama(prompt=prompt, model=model_name, max_tokens=max_tokens, temperature=temperature, stream=False, ollama_url=ollama_url)

            if not res["success"]:
                st.error(res["text"])
                st.session_state.conversation.append({"role": "assistant", "text": res["text"], "time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")})
            else:
                assistant_text = res["text"]
                st.session_state.conversation.append({"role": "assistant", "text": assistant_text, "time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")})
                st.success("Assistant response:")
                st.write(assistant_text)
                # optional: speak response
                if st.sidebar.checkbox("Enable TTS for replies", value=False):
                    speak_text(assistant_text)
