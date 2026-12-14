import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

# --------------------------------------------------
# Configuration
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

st.set_page_config(
    page_title="AI Recruitment Assistant",
    page_icon="🤖",
    layout="wide"
)

# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("🤖 AI Recruitment Assistant")
st.subheader(
    "AI-powered candidate screening for recruitment agencies"
)

# --------------------------------------------------
# Check API key
# --------------------------------------------------

if not api_key:
    st.error(
        "GEMINI_API_KEY is missing. "
        "Please check your .env file."
    )
    st.stop()

client = genai.Client(api_key=api_key)

# --------------------------------------------------
# Job Description
# --------------------------------------------------

st.markdown("### 📋 Job Description")

job_description = st.text_area(
    "Paste the job description",
    height=250,
    placeholder=(
        "Example:\n"
        "We are looking for a Python Developer with 2+ years "
        "of experience..."
    )
)

# --------------------------------------------------
# Resume Upload
# --------------------------------------------------

st.markdown("### 📄 Candidate Resume")

uploaded_file = st.file_uploader(
    "Upload candidate resume (PDF)",
    type=["pdf"]
)

# --------------------------------------------------
# Optional text resume
# --------------------------------------------------

st.markdown("**Or paste the resume text:**")

resume_text = st.text_area(
    "Resume text",
    height=250,
    placeholder="Paste candidate resume here if you don't have a PDF."
)

# --------------------------------------------------
# Extract PDF text
# --------------------------------------------------

def extract_pdf_text(uploaded_pdf):
    try:
        reader = PdfReader(uploaded_pdf)

        pages = []

        for page in reader.pages:
            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages)

    except Exception as e:
        st.error(f"Could not read the PDF: {e}")
        return ""


# --------------------------------------------------
# Analyze Candidate
# --------------------------------------------------

if st.button("🔍 Analyze Candidate", type="primary"):

    if not job_description.strip():
        st.warning("Please enter a job description.")
        st.stop()

    # Get resume from PDF or text
    if uploaded_file is not None:

        resume = extract_pdf_text(uploaded_file)

        if not resume.strip():
            st.error(
                "The PDF does not contain readable text. "
                "Please try another PDF or paste the resume text."
            )
            st.stop()

    elif resume_text.strip():

        resume = resume_text

    else:

        st.warning(
            "Please upload a PDF resume or paste resume text."
        )
        st.stop()

    # --------------------------------------------------
    # AI Prompt
    # --------------------------------------------------

    prompt = f"""
You are an AI recruitment screening assistant.

Analyze the candidate resume against the job description.

JOB DESCRIPTION:
{job_description}

CANDIDATE RESUME:
{resume}

Provide a clear recruiter-friendly assessment.

Include:

1. Overall Match Score from 0 to 100
2. Matching Skills
3. Missing or Weak Skills
4. Relevant Experience
5. Potential Concerns
6. Recommendation:
   SHORTLIST, REVIEW, or REJECT
7. A short explanation of the recommendation

Important rules:

- Use only information contained in the resume.
- Do not invent qualifications or experience.
- Do not make decisions based on protected characteristics.
- This is a recruitment screening aid, not an automatic hiring decision.
- Keep the analysis concise and easy for a recruiter to understand.
"""

    # --------------------------------------------------
    # Gemini Analysis
    # --------------------------------------------------

    with st.spinner("🤖 AI is analyzing the candidate..."):

        try:

            response = client.interactions.create(
                model="gemini-3.5-flash-lite",
                input=prompt
            )

            result = response.output_text

            st.success("Analysis completed!")

            st.markdown("---")
            st.markdown("## 🎯 Candidate Analysis")

            # --------------------------------------------------
            # Professional result display
            # --------------------------------------------------

            st.markdown("### 📊 Screening Result")

            # Display the complete AI assessment
            st.markdown(result)

            st.markdown("---")

            st.caption(
            "⚠️ AI-generated screening assistance only. "
            "Recruiters should review the original resume before making "
            "employment decisions."
            )

        except Exception as e:

            st.error(
                f"Something went wrong: {e}"
            )