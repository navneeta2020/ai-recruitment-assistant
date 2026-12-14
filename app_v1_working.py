import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

st.set_page_config(
    page_title="AI Recruitment Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Recruitment Assistant")
st.subheader("AI-powered resume screening for recruitment agencies")

if not api_key:
    st.error("GEMINI_API_KEY is not configured. Please check your .env file.")
    st.stop()

# Create Gemini client
client = genai.Client(api_key=api_key)

job_description = st.text_area(
    "📋 Job Description",
    height=250,
    placeholder="Paste the job description here..."
)

resume = st.text_area(
    "📄 Candidate Resume",
    height=300,
    placeholder="Paste the candidate's resume here..."
)

if st.button("🔍 Analyze Candidate", type="primary"):

    if not job_description.strip() or not resume.strip():
        st.warning(
            "Please provide both the job description and candidate resume."
        )
        st.stop()

    with st.spinner("AI is analyzing the candidate..."):

        prompt = f"""
You are an AI recruitment screening assistant.

Analyze the candidate resume against the job description.

JOB DESCRIPTION:
{job_description}

CANDIDATE RESUME:
{resume}

Provide the following:

1. Overall Match Score from 0 to 100
2. Matching Skills
3. Missing or Weak Skills
4. Relevant Experience
5. Potential Concerns
6. Recommendation: SHORTLIST, REVIEW, or REJECT
7. A short explanation for the recommendation

Important:
- Base the analysis only on information provided.
- Do not invent candidate experience or qualifications.
- Do not make decisions based on age, gender, religion, race, nationality,
  disability, or other protected characteristics.
- This is a screening aid for recruiters, not an automatic hiring decision.
"""

        try:
            response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt
            )

            result = response.output_text

            st.success("Analysis completed!")

            st.markdown("### 🎯 Candidate Analysis")
            st.markdown(result)

        except Exception as e:
            st.error(f"Something went wrong: {e}")