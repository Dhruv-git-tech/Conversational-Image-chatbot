import streamlit as st
from PIL import Image
import io
import base64
import requests
import os
from dotenv import load_dotenv

# --- Load API Key from .env ---
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# --- Sidebar: About Conversational Image Chatbot ---
st.sidebar.title("✨ About Conversational Image Chatbot")
st.sidebar.info(
    "Conversational Image Chatbot lets you chat with Google Gemini about any image you upload. "
    "Ask follow-up questions, explore details, and get instant answers in a friendly chat format! \n\n"
    "🔑 [Get your free Gemini API key](https://aistudio.google.com/app/apikey)\n"
    "💡 Try questions like:\n"
    "- What is happening in this image?\n"
    "- What colors do you see?\n"
    "- Is this object safe?\n"
    "- What emotion is shown?\n"
)

# --- API Key Check ---
if not api_key:
    st.sidebar.warning("Please set your GEMINI_API_KEY in a .env file in the project root.")
    st.stop()

# --- App Title ---
st.markdown(
    "<h1 style='text-align: center;'>🖼️💬 Conversational Image Chatbot</h1>"
    "<p style='text-align: center; color: #888;'>Chat with Gemini about your images – ask anything, get instant answers!</p>",
    unsafe_allow_html=True,
)

# --- Session State for Chat ---
if "chat" not in st.session_state:
    st.session_state.chat = []
if "image_bytes" not in st.session_state:
    st.session_state.image_bytes = None

# --- Upload Image ---
st.markdown("### 1️⃣ Upload an image")
uploaded_file = st.file_uploader(
    "Choose a photo (jpg, jpeg, png)", type=["jpg", "jpeg", "png"]
)
if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Your uploaded image", use_container_width=True)
    # Store image bytes for chat context
    img_bytes = io.BytesIO()
    image.save(img_bytes, format="PNG")
    st.session_state.image_bytes = img_bytes.getvalue()
    st.success("Image uploaded! Now ask a question below 👇")
else:
    st.session_state.image_bytes = None

# --- Clear Chat Button ---
if st.button("🧹 Clear chat & image"):
    st.session_state.chat = []
    st.session_state.image_bytes = None
    if hasattr(st, "rerun"):
        st.rerun()

# --- Q&A Chat Interface ---
def ask_gemini_api(question, image_bytes, api_key):
    # Convert image to base64
    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
    headers = {"Content-Type": "application/json"}
    params = {"key": api_key}
    data = {
        "contents": [
            {
                "parts": [
                    {"text": question},
                    {
                        "inline_data": {
                            "mime_type": "image/png",
                            "data": image_base64
                        }
                    }
                ]
            }
        ]
    }
    response = requests.post(endpoint, headers=headers, params=params, json=data)
    if response.status_code == 200:
        result = response.json()
        try:
            return result["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            return "Sorry, I couldn't understand Gemini's response."
    else:
        return f"Error: {response.status_code} - {response.text}"

if st.session_state.image_bytes:
    st.markdown("### 2️⃣ Ask Gemini about your image")
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Type your question...", key="user_input")
        submitted = st.form_submit_button("Ask Gemini 🤔")
    if submitted and user_input.strip():
        st.session_state.chat.append({"role": "user", "content": user_input})
        with st.spinner("Gemini is thinking..."):
            answer = ask_gemini_api(user_input, st.session_state.image_bytes, api_key)
        st.session_state.chat.append({"role": "assistant", "content": answer})

    # --- Display Chat History as Bubbles ---
    for msg in st.session_state.chat:
        if msg["role"] == "user":
            with st.chat_message("user", avatar="🧑‍💻"):
                st.markdown(msg["content"])
        else:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(msg["content"])
else:
    st.info("Upload an image to start chatting with Gemini Vision!")

# --- Footer ---
st.markdown(
    "<hr><center><small>Made with ❤️ and Gemini Vision API | Unique Q&A for your images</small></center>",
    unsafe_allow_html=True,
)
