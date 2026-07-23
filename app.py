import streamlit as st
from pypdf import PdfReader
import google.generativeai as genai

# ==========================
# GEMINI CONFIGURATION
# ==========================

GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"

genai.configure(api_key=GEMINI_API_KEY)

gemini_model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# ==========================
# SESSION STATE
# ==========================

if "question_count" not in st.session_state:
    st.session_state.question_count = 0

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ==========================
# TITLE
# ==========================

st.title("📚 AI Student Learning Assistant")

uploaded_file = st.file_uploader(
    "Upload PDF",
    type="pdf"
)

# ==========================
# PDF PROCESSING
# ==========================

if uploaded_file:

    reader = PdfReader(uploaded_file)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text

    # Dashboard

    words = text.split()

    unique_words = set(words)

    topic_count = len(unique_words) // 20

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    col1.metric("PDF Uploaded", "Yes")
    col2.metric("Topics", topic_count)
    col3.metric(
        "Questions Asked",
        st.session_state.question_count
    )

    st.markdown("---")

    # Summary

    st.subheader("📄 Summary")

    summary_prompt = f"""
    Summarize the following study material
    in 5-8 bullet points.

    {text[:12000]}
    """

    try:

        summary_response = gemini_model.generate_content(
            summary_prompt
        )

        summary = summary_response.text

        st.write(summary)

    except Exception as e:

        st.error(f"Summary Error: {e}")

        summary = "Summary unavailable."

    # Question Answering

    st.subheader("💬 Ask Questions")

    question = st.text_input(
        "Enter your question"
    )

    if question:

        st.session_state.question_count += 1

        prompt = f"""
        You are an AI Learning Assistant.

        Study Material:
        {text[:15000]}

        Question:
        {question}

        Give a detailed and easy-to-understand answer.
        """

        try:

            response = gemini_model.generate_content(
                prompt
            )

            answer = response.text

            st.session_state.chat_history.append(
                {
                    "question": question,
                    "answer": answer
                }
            )

            st.subheader("✅ Answer")

            st.success(answer)

        except Exception as e:

            st.error(f"Gemini Error: {e}")

    # AI Quiz Generator

    st.subheader("❓ AI Quiz Generator")

    if st.button("Generate Quiz"):

        quiz_prompt = f"""
        Generate 5 multiple choice questions
        from the following study material.

        Include answers.

        {text[:12000]}
        """

        try:

            quiz_response = gemini_model.generate_content(
                quiz_prompt
            )

            st.write(quiz_response.text)

        except Exception as e:

            st.error(f"Quiz Error: {e}")

    # Chat History

    st.subheader("📝 Chat History")

    if st.session_state.chat_history:

        for chat in reversed(
            st.session_state.chat_history
        ):

            st.write(
                f"**Q:** {chat['question']}"
            )

            st.write(
                f"**A:** {chat['answer']}"
            )

            st.write("---")

    # Download Report

    report = f"""
AI STUDENT LEARNING REPORT

SUMMARY
{summary}

CHAT HISTORY
"""

    for chat in st.session_state.chat_history:

        report += f"\nQ: {chat['question']}\n"
        report += f"A: {chat['answer']}\n"

    st.download_button(
        label="📥 Download Report",
        data=report,
        file_name="study_report.txt",
        mime="text/plain"
    )

else:

    st.info("Upload a PDF to begin.")