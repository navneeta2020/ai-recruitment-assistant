import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Recruitment Assistant",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# HEADER
# ============================================================

st.title("🤖 AI Recruitment Assistant")

st.subheader(
    "AI-powered candidate screening for recruitment agencies"
)

st.markdown(
    "Upload a job description and candidate resume to get "
    "an AI-assisted screening assessment."
)


# ============================================================
# API KEY CHECK
# ============================================================

if not api_key:
    st.error(
        "GEMINI_API_KEY is missing. "
        "Please check your .env file."
    )
    st.stop()


# ============================================================
# GEMINI CLIENT
# ============================================================

client = genai.Client(api_key=api_key)


# ============================================================
# JOB DESCRIPTION
# ============================================================

st.markdown("### 📋 Job Description")

job_description = st.text_area(
    "Paste the job description",
    height=250,
    placeholder=(
        "Example:\n\n"
        "We are looking for a Python Developer with 2+ years "
        "of experience.\n\n"
        "Requirements:\n"
        "- Python\n"
        "- Django or Flask\n"
        "- REST APIs\n"
        "- SQL\n"
        "- Git\n"
        "- Cloud knowledge"
    )
)


# ============================================================
# RESUME UPLOAD
# ============================================================

st.markdown("### 📄 Candidate Resume")

uploaded_file = st.file_uploader(
    "Upload candidate resume (PDF)",
    type=["pdf"]
)


# ============================================================
# RESUME TEXT FALLBACK
# ============================================================

st.markdown("**Or paste the resume text:**")

resume_text = st.text_area(
    "Resume text",
    height=250,
    placeholder=(
        "Paste the candidate resume here if you "
        "don't have a PDF."
    )
)


# ============================================================
# PDF TEXT EXTRACTION
# ============================================================

def extract_pdf_text(uploaded_pdf):
    """
    Extract text from a PDF resume.
    """

    try:

        reader = PdfReader(uploaded_pdf)

        pages = []

        for page in reader.pages:

            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages)

    except Exception as e:

        st.error(
            f"Could not read the PDF: {e}"
        )

        return ""


# ============================================================
# AI RESPONSE PARSER
# ============================================================

def get_section(text, section_name, next_sections):
    """
    Extract a section from the structured Gemini response.
    """

    start_marker = f"{section_name}:"

    if start_marker not in text:
        return ""

    content = text.split(
        start_marker,
        1
    )[1]

    for next_section in next_sections:

        marker = f"{next_section}:"

        if marker in content:

            content = content.split(
                marker,
                1
            )[0]

    return content.strip()


# ============================================================
# ANALYZE CANDIDATE BUTTON
# ============================================================

if st.button(
    "🔍 Analyze Candidate",
    type="primary",
    use_container_width=True
):

    # --------------------------------------------------------
    # Validate Job Description
    # --------------------------------------------------------

    if not job_description.strip():

        st.warning(
            "Please enter a job description."
        )

        st.stop()


    # --------------------------------------------------------
    # Get Resume
    # --------------------------------------------------------

    if uploaded_file is not None:

        resume = extract_pdf_text(
            uploaded_file
        )

        if not resume.strip():

            st.error(
                "The PDF does not contain readable text. "
                "Please try another PDF or paste the resume "
                "text manually."
            )

            st.stop()

    elif resume_text.strip():

        resume = resume_text

    else:

        st.warning(
            "Please upload a PDF resume or paste "
            "resume text."
        )

        st.stop()


    # --------------------------------------------------------
    # AI PROMPT
    # --------------------------------------------------------

    prompt = f"""
You are an AI recruitment screening assistant.

Your job is to compare a candidate resume against
a job description and provide a recruiter-friendly
screening assessment.

========================
JOB DESCRIPTION
========================

{job_description}


========================
CANDIDATE RESUME
========================

{resume}


========================
REQUIRED OUTPUT
========================

Provide your response in EXACTLY this format:

MATCH_SCORE: [number from 0 to 100]

RECOMMENDATION: [SHORTLIST, REVIEW, or REJECT]

MATCHING_SKILLS:
- [skill]
- [skill]
- [skill]

MISSING_SKILLS:
- [skill]
- [skill]

RELEVANT_EXPERIENCE:
- [brief point]
- [brief point]

POTENTIAL_CONCERNS:
- [brief point]

SUMMARY:
[2-3 sentence recruiter-friendly explanation]


========================
IMPORTANT RULES
========================

1. Use only information contained in the resume.

2. Do not invent qualifications, skills, education,
   certifications, or experience.

3. Compare the candidate only against job-related
   requirements.

4. Do not make decisions based on:
   - age
   - gender
   - race
   - religion
   - nationality
   - disability
   - marital status
   - or other protected characteristics.

5. This system is a recruitment screening aid.
   It must not be treated as an automatic hiring decision.

6. Give a realistic match score based on the actual
   evidence in the resume.

7. Keep the response concise and easy for a recruiter
   to understand.

8. If a skill or qualification is not mentioned in
   the resume, do not assume the candidate has it.
"""


    # ========================================================
    # GEMINI ANALYSIS
    # ========================================================

    with st.spinner(
        "🤖 AI is analyzing the candidate..."
    ):

        try:

            response = client.interactions.create(
                model="gemini-3.5-flash-lite",
                input=prompt
            )

            result = response.output_text


            # ==================================================
            # SUCCESS MESSAGE
            # ==================================================

            st.success(
                "Analysis completed!"
            )

            st.markdown("---")

            st.markdown(
                "## 🎯 Candidate Screening"
            )


            # ==================================================
            # PARSE MATCH SCORE
            # ==================================================

            try:

                score_text = result.split(
                    "MATCH_SCORE:",
                    1
                )[1]

                score_text = score_text.split(
                    "RECOMMENDATION:",
                    1
                )[0]

                score = int(
                    score_text.strip()
                )

                # Keep score between 0 and 100
                score = max(
                    0,
                    min(100, score)
                )

            except Exception:

                score = 0


            # ==================================================
            # PARSE RECOMMENDATION
            # ==================================================

            try:

                recommendation = result.split(
                    "RECOMMENDATION:",
                    1
                )[1]

                recommendation = recommendation.split(
                    "MATCHING_SKILLS:",
                    1
                )[0]

                recommendation = (
                    recommendation.strip()
                )

            except Exception:

                recommendation = "REVIEW"


            # ==================================================
            # DISPLAY SCORE
            # ==================================================

            col1, col2 = st.columns(
                [1, 2]
            )


            with col1:

                st.metric(
                    label="🎯 Match Score",
                    value=f"{score}%"
                )


            with col2:

                recommendation_upper = (
                    recommendation.upper()
                )

                if "SHORTLIST" in recommendation_upper:

                    st.success(
                        "🟢 RECOMMENDATION: SHORTLIST"
                    )

                elif "REJECT" in recommendation_upper:

                    st.error(
                        "🔴 RECOMMENDATION: REJECT"
                    )

                else:

                    st.warning(
                        "🟡 RECOMMENDATION: REVIEW"
                    )


            # ==================================================
            # PARSE SECTIONS
            # ==================================================

            matching_skills = get_section(
                result,
                "MATCHING_SKILLS",
                [
                    "MISSING_SKILLS",
                    "RELEVANT_EXPERIENCE",
                    "POTENTIAL_CONCERNS",
                    "SUMMARY"
                ]
            )


            missing_skills = get_section(
                result,
                "MISSING_SKILLS",
                [
                    "RELEVANT_EXPERIENCE",
                    "POTENTIAL_CONCERNS",
                    "SUMMARY"
                ]
            )


            experience = get_section(
                result,
                "RELEVANT_EXPERIENCE",
                [
                    "POTENTIAL_CONCERNS",
                    "SUMMARY"
                ]
            )


            concerns = get_section(
                result,
                "POTENTIAL_CONCERNS",
                [
                    "SUMMARY"
                ]
            )


            summary = get_section(
                result,
                "SUMMARY",
                []
            )


            # ==================================================
            # DISPLAY ANALYSIS
            # ==================================================

            st.markdown("---")


            left, right = st.columns(
                2
            )


            # --------------------------------------------------
            # LEFT COLUMN
            # --------------------------------------------------

            with left:

                st.markdown(
                    "### ✅ Matching Skills"
                )

                if matching_skills:

                    st.markdown(
                        matching_skills
                    )

                else:

                    st.write(
                        "No matching skills identified."
                    )


                st.markdown(
                    "### 💼 Relevant Experience"
                )

                if experience:

                    st.markdown(
                        experience
                    )

                else:

                    st.write(
                        "No relevant experience identified."
                    )


            # --------------------------------------------------
            # RIGHT COLUMN
            # --------------------------------------------------

            with right:

                st.markdown(
                    "### ⚠️ Missing Skills"
                )

                if missing_skills:

                    st.markdown(
                        missing_skills
                    )

                else:

                    st.write(
                        "No significant missing skills identified."
                    )


                st.markdown(
                    "### 🔎 Potential Concerns"
                )

                if concerns:

                    st.markdown(
                        concerns
                    )

                else:

                    st.write(
                        "No significant concerns identified."
                    )


            # ==================================================
            # RECRUITER SUMMARY
            # ==================================================

            st.markdown("---")

            st.markdown(
                "### 📝 Recruiter Summary"
            )

            if summary:

                st.info(
                    summary
                )

            else:

                st.info(
                    "No summary was generated."
                )


            # ==================================================
            # RAW AI RESPONSE
            # ==================================================

            with st.expander(
                "🔧 View AI analysis details"
            ):

                st.text(
                    result
                )


            # ==================================================
            # DISCLAIMER
            # ==================================================

            st.markdown("---")

            st.caption(
                "⚠️ AI-generated screening assistance only. "
                "Recruiters should review the original resume "
                "and make employment decisions using appropriate "
                "human judgment."
            )


        except Exception as e:

            st.error(
                f"Something went wrong: {e}"
            )