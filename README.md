# AI Translation Studio

AI Translation Studio is a Generative AI-powered web application built using Streamlit, Google Gemini API, and Google Text-to-Speech (gTTS). It enables users to translate text into multiple languages, convert the translated text into speech, and download the generated audio.

A Streamlit application that translates text or uploaded files using the Gemini API and converts the translated text into speech with gTTS.


## Features
- Translate plain text into multiple languages
- Powered by Google Gemini API for efficient translation
- Upload and translate TXT, CSV, Excel, and PDF files
- Configure the Gemini API key from the sidebar
- Convert translated text to speech using Google Text-To-Speech converted (gTTS)
- Generate MP3 audio from the translated text
- Download translated speech as an MP3 file

## Tech Stack
- Technology
- Python: Programming Language
- Streamlit: Web Application Framework
- Google Gemini API (google-genai): AI-powered Translator
- Google Text-to-Speech (gTTS):	Text-to-Speech Conversion

## Setup
1. Create a Python environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a .env file or set the GEMINI_API_KEY environment variable.
3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Notes
- The Gemini API key is required for translation.
- The app uses the Google Gemini API endpoint with an API key.

## How to Use
1. Launch the application
2. Enter the API Key as generated with Gemini API Key
3. Enter the text you want to translate in the Input window
4. Select the target language
5. Click Translate button to Generate the Translation of the Text entered into Input window
6. Review the translated text
7. Click Generate Speech
8. Listen to the generated audio
9. Download the MP3 file


## Supported Languages
The current user interface supports:
- Hindi
- Bengali
- Spanish
- French
- German
- Japanese
- Arabic
- Portuguese
- Italian
- Korean