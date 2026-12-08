import streamlit as st
from google import genai
from pypdf import PdfReader
import json
from datetime import datetime


# ==================================
# 1. PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="AI NEXUS",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================
# 2. SESSION STATE
# ==================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "interaction_id" not in st.session_state:
    st.session_state.interaction_id = None

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = ""

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True


# ==================================
# 3. GEMINI CONNECTION
# ==================================

client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

MODEL = "gemini-3.5-flash-lite"


# ==================================
# 4. THEME SETTINGS
# ==================================

if st.session_state.dark_mode:

    background = "#101827"
    card = "#1c293b"
    text = "#f1f5f9"
    accent = "#8b5cf6"

else:

    background = "#f5f7fb"
    card = "#ffffff"
    text = "#172033"
    accent = "#6d28d9"


# ==================================
# 5. CUSTOM CSS
# ==================================

st.markdown(f"""

<style>

.stApp {{
    background: {background};
    color: {text};
}}

[data-testid="stSidebar"] {{
    background: {card};
}}

.main-title {{
    font-size: 42px;
    font-weight: 800;
    text-align: center;
    background: linear-gradient(
        90deg,
        #8b5cf6,
        #06b6d4
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}

.subtitle {{
    text-align: center;
    font-size: 16px;
    opacity: 0.75;
}}

.feature-card {{
    background: {card};
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #64748b33;
    transition: 0.3s;
    margin-bottom: 12px;
}}

.feature-card:hover {{
    transform: translateY(-5px);
    border-color: {accent};
}}

.stButton button {{
    border-radius: 12px;
    border: none;
    transition: 0.3s;
}}

.stButton button:hover {{
    transform: scale(1.03);
}}

div[data-testid="stChatMessage"] {{
    border-radius: 15px;
    padding: 12px;
    animation: fadeIn 0.4s ease-in-out;
}}

@keyframes fadeIn {{
    from {{
        opacity: 0;
        transform: translateY(10px);
    }}

    to {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

</style>

""", unsafe_allow_html=True)


# ==================================
# 6. SIDEBAR
# ==================================

with st.sidebar:

    st.title("🤖 AI NEXUS")

    st.caption("Your Intelligent AI Workspace")

    st.divider()

    st.subheader("⚙️ Settings")

    if st.button("🌙 / ☀️ Change Theme"):

        st.session_state.dark_mode = (
            not st.session_state.dark_mode
        )

        st.rerun()

    st.divider()

    st.subheader("📄 PDF Assistant")

    uploaded_pdf = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    if uploaded_pdf:

        if uploaded_pdf.name != st.session_state.pdf_name:

            reader = PdfReader(uploaded_pdf)

            extracted_text = ""

            for page in reader.pages:

                extracted_text += (
                    page.extract_text() or ""
                ) + "\n"

            st.session_state.pdf_text = extracted_text
            st.session_state.pdf_name = uploaded_pdf.name

            st.session_state.interaction_id = None

            st.success("PDF uploaded successfully!")

    if st.session_state.pdf_name:

        st.info(
            f"Current document: {st.session_state.pdf_name}"
        )

    st.divider()

    st.subheader("💬 Conversation")

    if st.button("🗑️ Clear Chat"):

        st.session_state.messages = []

        st.session_state.interaction_id = None

        st.rerun()


# ==================================
# 7. MAIN DASHBOARD
# ==================================

st.markdown(
    '<div class="main-title">AI NEXUS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your Personal Advanced Generative AI Assistant'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown(
        f"""
        <div class="feature-card">
        <h3>🧠 Smart AI</h3>
        <p>Context-aware conversations</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        f"""
        <div class="feature-card">
        <h3>📄 PDF Intelligence</h3>
        <p>Ask questions about documents</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:

    st.markdown(
        f"""
        <div class="feature-card">
        <h3>🎤 Voice Assistant</h3>
        <p>Interact using your voice</p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# ==================================
# 8. DOWNLOAD CHAT HISTORY
# ==================================

if st.session_state.messages:

    chat_json = json.dumps(
        st.session_state.messages,
        indent=4
    )

    chat_txt = ""

    for msg in st.session_state.messages:

        chat_txt += (
            msg["role"].upper()
            + ":\n"
            + msg["content"]
            + "\n\n"
        )

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "📥 Download TXT",
            chat_txt,
            file_name="AI_NEXUS_Chat.txt"
        )

    with col2:

        st.download_button(
            "📥 Download JSON",
            chat_json,
            file_name="AI_NEXUS_Chat.json"
        )


# ==================================
# 9. DISPLAY CHAT HISTORY
# ==================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==================================
# 10. GEMINI RESPONSE FUNCTION
# ==================================

def get_ai_response(question):

    try:

        # Include PDF context when available.
        if st.session_state.interaction_id is None:

            if st.session_state.pdf_text:

                prompt = f"""
                Answer questions using this PDF document.

                DOCUMENT:
                {st.session_state.pdf_text[:50000]}

                USER QUESTION:
                {question}

                If the document does not contain the answer,
                clearly say so.
                """

            else:

                prompt = question

        else:

            prompt = question

        response = client.interactions.create(

            model=MODEL,

            input=prompt,

            previous_interaction_id=(
                st.session_state.interaction_id
            ) if st.session_state.interaction_id else None

        )

        st.session_state.interaction_id = response.id

        return response.output_text

    except Exception as e:

        return f"Gemini Error: {str(e)}"


# ==================================
# 11. VOICE INPUT
# ==================================

st.subheader("🎤 Voice Assistant")

audio_value = st.audio_input(
    "Record your question"
)

if audio_value:

    st.audio(audio_value)

    if st.button("Transcribe Voice"):

        with st.spinner("Converting voice to text..."):

            try:

                from google.genai import types

                audio_part = types.Part.from_bytes(
                    data=audio_value.getvalue(),
                    mime_type="audio/wav"
                )

                transcription = client.models.generate_content(

                    model=MODEL,

                    contents=[
                        "Transcribe the audio accurately. "
                        "Return only the spoken words.",
                        audio_part
                    ]

                )

                st.session_state.voice_question = (
                    transcription.text
                )

                st.success(
                    "Transcription completed!"
                )

                st.write(
                    st.session_state.voice_question
                )

            except Exception as e:

                st.error(str(e))


# ==================================
# 12. CHAT INPUT
# ==================================

prompt = st.chat_input(
    "Ask AI NEXUS anything..."
)

if prompt:

    st.session_state.messages.append({

        "role": "user",

        "content": prompt

    })

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("AI NEXUS is thinking..."):

            answer = get_ai_response(prompt)

            st.markdown(answer)

    st.session_state.messages.append({

        "role": "assistant",

        "content": answer

    })

    st.rerun()


# ==================================
# 13. VOICE QUESTION SUBMISSION
# ==================================

if st.session_state.get("voice_question"):

    if st.button("Send Voice Question"):

        voice_prompt = st.session_state.voice_question

        st.session_state.voice_question = ""

        st.session_state.messages.append({

            "role": "user",

            "content": voice_prompt

        })

        answer = get_ai_response(voice_prompt)

        st.session_state.messages.append({

            "role": "assistant",

            "content": answer

        })

        st.rerun()


# ==================================
# 14. FOOTER
# ==================================

st.divider()

st.markdown(

    """
    <center>
    <p>Built with Python | Streamlit | Google Gemini</p>
    <p>AI NEXUS - Advanced GenAI Portfolio Project</p>
    </center>
    """,

    unsafe_allow_html=True

)