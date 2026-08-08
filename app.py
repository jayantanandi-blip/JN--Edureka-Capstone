import io
import os
import time

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv
from gtts import gTTS
from pypdf import PdfReader

load_dotenv()

st.set_page_config(page_title="AI Translation Studio", page_icon="🗣️", layout="wide")

SUPPORTED_LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Bengali": "bn",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Japanese": "ja",
    "Arabic": "ar",
    "Portuguese": "pt",
    "Italian": "it",
    "Korean": "ko",
}


def extract_text_from_file(uploaded_file) -> str:
    if uploaded_file is None:
        raise ValueError("Please upload a file first.")

    filename = uploaded_file.name.lower()
    content = uploaded_file.read()

    if filename.endswith(".txt"):
        return content.decode("utf-8", errors="ignore")

    if filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(content))
        return df.to_string(index=False)

    if filename.endswith(".xlsx") or filename.endswith(".xls"):
        df = pd.read_excel(io.BytesIO(content))
        return df.to_string(index=False)

    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()

    raise ValueError("Unsupported file type. Please upload .txt, .csv, .xlsx, .xls, or .pdf")


def translate_with_gemini(text: str, target_language: str, api_key: str) -> str:
    if not text.strip():
        raise ValueError("Input text cannot be empty.")

    if not api_key:
        raise ValueError("Please enter your Gemini API key in the sidebar.")

    prompt = (
        f"Translate the following text into {target_language}. "
        "Return only the translated text and preserve the original meaning and formatting.\n\n"
        f"Text:\n{text}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2},
    }

    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
    )

    max_retries = 3
    response = None
    for attempt in range(max_retries):
        try:
            response = requests.post(f"{endpoint}?key={api_key}", json=payload, timeout=60)
            response.raise_for_status()
            break
        except requests.HTTPError as exc:
            if getattr(exc.response, "status_code", None) == 429 and attempt < max_retries - 1:
                headers = getattr(getattr(exc, "response", None), "headers", {}) or {}
                retry_after = headers.get("Retry-After") if hasattr(headers, "get") else None
                if isinstance(retry_after, str) and retry_after.isdigit():
                    delay = int(retry_after)
                else:
                    delay = 2 * (attempt + 1)
                time.sleep(delay)
                continue
            raise
    if response is None:
        raise ValueError("The Gemini API request did not complete successfully.")

    data = response.json()
    if "candidates" not in data or not data["candidates"]:
        raise ValueError("The Gemini API returned an empty response.")

    text_parts = data["candidates"][0].get("content", {}).get("parts", [])
    if not text_parts:
        raise ValueError("The Gemini API did not return any translated content.")

    return text_parts[0].get("text", "").strip()


def generate_audio(text: str, language_code: str) -> bytes:
    if not text.strip():
        raise ValueError("Translation text is empty. Nothing to convert to audio.")

    audio_buffer = io.BytesIO()
    tts = gTTS(text=text, lang=language_code, slow=False)
    tts.write_to_fp(audio_buffer)
    audio_buffer.seek(0)
    return audio_buffer.getvalue()


st.title("🗣️ AI Translation Studio")
st.caption("Translate text or files using Gemini and convert the result into speech with gTTS.")

with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("Gemini API Key", type="password", value=os.getenv("GEMINI_API_KEY", ""))
    st.caption("Create a key from Google AI Studio and paste it here.")

    st.markdown("---")
    st.header("Instructions")
    st.write("1. Paste text or upload a supported file.")
    st.write("2. Pick the target language.")
    st.write("3. Click translate and optionally generate audio.")

col1, col2 = st.columns([1.2, 0.8])
with col1:
    st.subheader("Input")
    source_text = st.text_area(
        "Enter text to translate",
        height=220,
        placeholder="Type or paste any text here...",
    )

    uploaded_file = st.file_uploader(
        "Or upload a file",
        type=["txt", "csv", "xlsx", "xls", "pdf"],
        help="Supported formats: TXT, CSV, Excel, and PDF",
    )

    if uploaded_file is not None:
        st.info(f"Loaded file: {uploaded_file.name}")

with col2:
    st.subheader("Settings")
    target_language_name = st.selectbox("Target language", list(SUPPORTED_LANGUAGES.keys()), index=0)
    target_language_code = SUPPORTED_LANGUAGES[target_language_name]
    st.text_input("Language code", value=target_language_code, disabled=True)

if st.button("Translate", type="primary"):
    try:
        if uploaded_file is not None:
            source_text = extract_text_from_file(uploaded_file)

        if not source_text.strip():
            st.warning("Please enter some text or upload a file with readable content.")
            st.stop()

        with st.spinner("Translating text with Gemini..."):
            translated_text = translate_with_gemini(source_text, target_language_name, api_key)

        st.success("Translation completed successfully.")
        st.subheader("Translated Text")
        st.text_area("", translated_text, height=220)
        st.session_state["translated_text"] = translated_text
        st.session_state["target_language_code"] = target_language_code
    except requests.HTTPError as exc:
        if getattr(exc.response, "status_code", None) == 429:
            st.error("The Gemini API is rate-limiting requests. Please wait a moment and try again.")
        else:
            st.error(f"Gemini API request failed: {exc}")
    except ValueError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(f"Unexpected error: {exc}")

if "translated_text" in st.session_state:
    st.markdown("---")
    st.subheader("Audio Output")
    if st.button("Generate Audio"):
        try:
            audio_bytes = generate_audio(st.session_state["translated_text"], st.session_state["target_language_code"])
            st.audio(audio_bytes, format="audio/mpeg")
            st.download_button(
                label="Download MP3",
                data=audio_bytes,
                file_name="translated_audio.mp3",
                mime="audio/mpeg",
            )
        except Exception as exc:
            st.error(f"Audio generation failed: {exc}")
