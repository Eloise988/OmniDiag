import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import base64
import tempfile
import speech_recognition as sr

# Load environment variables
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Page setup
st.set_page_config(page_title="OmniDiag | Smart Fault Analyzer", page_icon="🤖", layout="wide")

# --- Custom CSS ---
st.markdown("""
    <style>
        body {
            background: radial-gradient(circle at top left, #0f2027, #203a43, #2c5364);
            color: white;
        }
        .stTextArea textarea {
            background-color: rgba(15, 32, 39, 0.9);
            color: white;
            border-radius: 10px;
            border: 1px solid #00c6ff;
        }
        div.stButton > button {
            background: linear-gradient(to right, #0072ff, #00c6ff);
            color: white;
            font-weight: bold;
            border-radius: 10px;
            transition: 0.3s;
        }
        div.stButton > button:hover {
            transform: scale(1.05);
        }
        .response-box {
            background-color: rgba(255, 255, 255, 0.08);
            padding: 15px;
            border-radius: 10px;
            margin-top: 10px;
        }
        .header {
            text-align: center;
            color: #00c6ff;
            font-size: 2rem;
            margin-bottom: 5px;
        }
        .subheader {
            text-align: center;
            color: #cce7ff;
            margin-bottom: 30px;
        }
    </style>
""", unsafe_allow_html=True)

# --- App Header ---
st.markdown("<h1 class='header'>🔍 OmniDiag</h1>", unsafe_allow_html=True)
st.markdown("<p class='subheader'>Multimodal fault diagnostics powered by Gemini AI</p>", unsafe_allow_html=True)

# --- Sidebar ---
st.sidebar.title("🧰 Tools & Settings")
st.sidebar.info("You can describe faults, upload system images, or use voice input to analyze issues.")
st.sidebar.markdown("---")

# --- Session state for history ---
if "history" not in st.session_state:
    st.session_state.history = []

# --- Voice Input ---
def record_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎙️ Speak now...")
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio)
            st.success(f"Recognized: {text}")
            return text
        except sr.UnknownValueError:
            st.error("Could not understand the audio.")
        except sr.RequestError:
            st.error("Voice recognition service unavailable.")
    return None

# --- Input Area ---
col1, col2 = st.columns([3, 1])

with col1:
    user_prompt = st.text_area("🧠 Describe the issue or fault", placeholder="Example: The cooling fan vibrates and produces a burning smell...")

with col2:
    voice_button = st.button("🎤 Speak")
    if voice_button:
        voice_input = record_voice()
        if voice_input:
            user_prompt = voice_input

uploaded_image = st.file_uploader("📸 Upload a photo (optional)", type=["jpg", "jpeg", "png"])

# --- Analyze Button ---
if st.button("🔍 Run Diagnostic"):
    if not user_prompt and not uploaded_image:
        st.warning("Please enter a description or upload an image.")
    else:
        with st.spinner("Analyzing with Gemini... please wait ⏳"):
            model = genai.GenerativeModel("gemini-1.5-flash")
            input_data = []
            if user_prompt:
                input_data.append(user_prompt)
            if uploaded_image:
                input_data.append({
                    "mime_type": uploaded_image.type,
                    "data": uploaded_image.read()
                })
            response = model.generate_content(input_data)
            result = response.text

            st.session_state.history.append({
                "input": user_prompt if user_prompt else "(Image input)",
                "response": result
            })

# --- Display History ---
if st.session_state.history:
    st.markdown("## 🧾 Diagnostic History")
    for item in reversed(st.session_state.history):
        st.markdown(f"""
        <div class='response-box'>
        <b>🗣️ Input:</b> {item['input']}  
        <br>
        <b>🤖 Response:</b> {item['response']}
        </div>
        """, unsafe_allow_html=True)
