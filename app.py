import os
import re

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

st.write(
    "Upload a job description and multiple candidate resumes "
    "to compare and rank candidates using AI."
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

client = genai.Client(
    api_key=api_key
)


# ============================================================
# JOB DESCRIPTION
# ============================================================

st.markdown("### 📋 Job Description")

job_description = st.text_area(
    "Paste the job description",
    height=250,
    placeholder="""Example:

We are looking for a Python Developer with 2+ years
of experience.

Requirements:
- Python
- Django or Flask
- REST APIs
- SQL
- Git
- Cloud knowledge
"""
)


# ============================================================
# RESUME UPLOAD
# ============================================================

st.markdown("### 📄 Candidate Resumes")

uploaded_files = st.file_uploader(
    "Upload one or more candidate resumes",
    type=["pdf"],
    accept_multiple_files=True,
    help="You can upload multiple PDF resumes."
)


# ============================================================
# MANUAL RESUME FALLBACK
# ============================================================

st.markdown("### 📝 Or Paste One Resume")

resume_text = st.text_area(
    "Resume text",
    height=180,
    placeholder="Paste a candidate resume here if you don't have a PDF."
)


# ============================================================
# PDF TEXT EXTRACTION
# ============================================================

def extract_pdf_text(uploaded_pdf):
    """
    Extract text from an uploaded PDF.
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

        return f"PDF_ERROR: {str(e)}"


# ============================================================
# EXTRACT MATCH SCORE
# ============================================================

def extract_score(text):
    """
    Extract the MATCH_SCORE from Gemini response.
    """

    match = re.search(
        r"MATCH_SCORE\s*:\s*(\d+)",
        text,
        re.IGNORECASE
    )

    if match:

        score = int(match.group(1))

        return max(
            0,
            min(100, score)
        )

    return 0


# ============================================================
# EXTRACT RECOMMENDATION
# ============================================================

def extract_recommendation(text):
    """
    Extract recommendation from Gemini response.
    """

    match = re.search(
        r"RECOMMENDATION\s*:\s*(SHORTLIST|REVIEW|REJECT)",
        text,
        re.IGNORECASE
    )

    if match:

        return match.group(1).upper()

    return "REVIEW"


# ============================================================
# EXTRACT CANDIDATE NAME
# ============================================================

def extract_candidate_name(text, filename):
    """
    Extract candidate name from AI response.
    Falls back to PDF filename.
    """

    match = re.search(
        r"CANDIDATE_NAME\s*:\s*(.+)",
        text,
        re.IGNORECASE
    )

    if match:

        name = match.group(1).strip()

        if name and name.lower() not in [
            "unknown",
            "not available",
            "not provided"
        ]:

            return name

    # Remove .pdf from filename
    filename_without_extension = os.path.splitext(
        filename
    )[0]

    return filename_without_extension


# ============================================================
# EXTRACT SECTION
# ============================================================

def get_section(
    text,
    section_name,
    next_sections
):
    """
    Extract a named section from Gemini's response.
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
# ANALYZE ONE CANDIDATE
# ============================================================

def analyze_candidate(
    job_description,
    resume
):
    """
    Send one candidate resume to Gemini.
    """

    prompt = f"""
You are an AI recruitment screening assistant.

Compare the candidate resume against the job description.

JOB DESCRIPTION:
{job_description}

CANDIDATE RESUME:
{resume}

Return the assessment in EXACTLY this format:

CANDIDATE_NAME: [candidate's name if clearly available]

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

IMPORTANT RULES:

1. Use only information contained in the resume.

2. Never invent qualifications, skills, education,
   certifications, or experience.

3. Base the score only on job-related qualifications.

4. Do not consider protected characteristics such as:
   age, gender, race, religion, disability, marital status,
   nationality, or other protected characteristics.

5. This is an AI-assisted screening tool.
   It must not be treated as an automatic hiring decision.

6. If information is missing from the resume,
   treat it as unknown rather than assuming the candidate
   does not have it.

7. Give a realistic score from 0 to 100.

8. Keep the assessment concise.

9. Return the requested labels exactly as written.
"""

    try:

        response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt
        )

        return response.output_text

    except Exception as e:

        return f"AI_ERROR: {str(e)}"


# ============================================================
# ANALYZE BUTTON
# ============================================================

if st.button(
    "🔍 Analyze All Candidates",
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
    # Build Candidate List
    # --------------------------------------------------------

    candidates = []


    # --------------------------------------------------------
    # Process Uploaded PDFs
    # --------------------------------------------------------

    if uploaded_files:

        for uploaded_file in uploaded_files:

            resume = extract_pdf_text(
                uploaded_file
            )

            if resume.startswith(
                "PDF_ERROR:"
            ):

                st.warning(
                    f"Could not read {uploaded_file.name}: "
                    f"{resume}"
                )

                continue


            if not resume.strip():

                st.warning(
                    f"No readable text found in "
                    f"{uploaded_file.name}."
                )

                continue


            candidates.append(
                {
                    "filename": uploaded_file.name,
                    "resume": resume
                }
            )


    # --------------------------------------------------------
    # Process Manually Pasted Resume
    # --------------------------------------------------------

    if resume_text.strip():

        candidates.append(
            {
                "filename": "Manual Resume",
                "resume": resume_text
            }
        )


    # --------------------------------------------------------
    # Validate Candidate List
    # --------------------------------------------------------

    if not candidates:

        st.warning(
            "Please upload at least one PDF resume "
            "or paste a resume."
        )

        st.stop()


    # ========================================================
    # SCREENING START
    # ========================================================

    st.markdown("---")

    st.subheader(
        "🤖 AI Screening in Progress"
    )

    total_candidates = len(candidates)

    progress_bar = st.progress(0)

    status_text = st.empty()

    results = []


    # ========================================================
    # ANALYZE EACH CANDIDATE
    # ========================================================

    for index, candidate in enumerate(candidates):

        candidate_number = index + 1

        status_text.write(
            f"Analyzing candidate "
            f"{candidate_number} of "
            f"{total_candidates}: "
            f"{candidate['filename']}"
        )


        # ----------------------------------------------------
        # Gemini
        # ----------------------------------------------------

        ai_result = analyze_candidate(
            job_description,
            candidate["resume"]
        )


        # ----------------------------------------------------
        # API ERROR
        # ----------------------------------------------------

        if ai_result.startswith(
            "AI_ERROR:"
        ):

            results.append(
                {
                    "filename": candidate["filename"],
                    "name": candidate["filename"],
                    "score": 0,
                    "recommendation": "ERROR",
                    "result": ai_result
                }
            )


        else:

            score = extract_score(
                ai_result
            )

            recommendation = extract_recommendation(
                ai_result
            )

            name = extract_candidate_name(
                ai_result,
                candidate["filename"]
            )

            results.append(
                {
                    "filename": candidate["filename"],
                    "name": name,
                    "score": score,
                    "recommendation": recommendation,
                    "result": ai_result
                }
            )


        # ----------------------------------------------------
        # Progress
        # ----------------------------------------------------

        progress_bar.progress(
            candidate_number / total_candidates
        )


    # ========================================================
    # FINISHED
    # ========================================================

    status_text.success(
        f"✅ Screening completed for "
        f"{total_candidates} candidate(s)."
    )


    # ========================================================
    # SORT BY SCORE
    # ========================================================

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )


    # ========================================================
    # SAVE RESULTS
    # ========================================================

    st.session_state[
        "screening_results"
    ] = results


# ============================================================
# DISPLAY RESULTS
# ============================================================

if "screening_results" in st.session_state:

    results = st.session_state[
        "screening_results"
    ]


    # ========================================================
    # RANKING HEADER
    # ========================================================

    st.markdown("---")

    st.header(
        "🏆 Candidate Ranking"
    )


    # ========================================================
    # SUMMARY METRICS
    # ========================================================

    total = len(results)

    shortlist_count = sum(
        1
        for result in results
        if result["recommendation"] == "SHORTLIST"
    )

    review_count = sum(
        1
        for result in results
        if result["recommendation"] == "REVIEW"
    )

    reject_count = sum(
        1
        for result in results
        if result["recommendation"] == "REJECT"
    )

    valid_scores = [
        result["score"]
        for result in results
        if result["recommendation"] != "ERROR"
    ]

    if valid_scores:

        average_score = (
            sum(valid_scores)
            / len(valid_scores)
        )

    else:

        average_score = 0


    col1, col2, col3, col4, col5 = st.columns(5)


    with col1:

        st.metric(
            "👥 Candidates",
            total
        )


    with col2:

        st.metric(
            "🟢 Shortlist",
            shortlist_count
        )


    with col3:

        st.metric(
            "🟡 Review",
            review_count
        )


    with col4:

        st.metric(
            "🔴 Reject",
            reject_count
        )


    with col5:

        st.metric(
            "📊 Average Match",
            f"{average_score:.0f}%"
        )


    # ========================================================
    # RANKING TABLE
    # ========================================================

    st.markdown(
        "### 📊 Screening Results"
    )


    table_data = []


    for index, result in enumerate(results):

        recommendation = result[
            "recommendation"
        ]


        if recommendation == "SHORTLIST":

            display_recommendation = (
                "🟢 SHORTLIST"
            )

        elif recommendation == "REJECT":

            display_recommendation = (
                "🔴 REJECT"
            )

        elif recommendation == "ERROR":

            display_recommendation = (
                "⚠️ ERROR"
            )

        else:

            display_recommendation = (
                "🟡 REVIEW"
            )


        table_data.append(
            {
                "Rank": index + 1,
                "Candidate": result["name"],
                "Match Score": f"{result['score']}%",
                "Recommendation": display_recommendation
            }
        )


    st.dataframe(
        table_data,
        use_container_width=True,
        hide_index=True
    )


    # ========================================================
    # TOP CANDIDATE
    # ========================================================

    if results:

        top_candidate = results[0]

        if top_candidate["recommendation"] != "ERROR":

            st.markdown("---")

            st.subheader(
                "⭐ Top Matching Candidate"
            )

            top_col1, top_col2, top_col3 = st.columns(3)


            with top_col1:

                st.metric(
                    "Candidate",
                    top_candidate["name"]
                )


            with top_col2:

                st.metric(
                    "Match Score",
                    f"{top_candidate['score']}%"
                )


            with top_col3:

                if (
                    top_candidate["recommendation"]
                    == "SHORTLIST"
                ):

                    st.success(
                        "🟢 SHORTLIST"
                    )

                elif (
                    top_candidate["recommendation"]
                    == "REJECT"
                ):

                    st.error(
                        "🔴 REJECT"
                    )

                else:

                    st.warning(
                        "🟡 REVIEW"
                    )


    # ========================================================
    # DETAILED RESULTS
    # ========================================================

    st.markdown("---")

    st.header(
        "🔎 Detailed Candidate Analysis"
    )


    for index, result in enumerate(results):

        rank = index + 1

        recommendation = result[
            "recommendation"
        ]


        if recommendation == "SHORTLIST":

            icon = "🟢"

        elif recommendation == "REJECT":

            icon = "🔴"

        elif recommendation == "ERROR":

            icon = "⚠️"

        else:

            icon = "🟡"


        # ====================================================
        # ONE EXPANDER PER CANDIDATE
        # ====================================================

        with st.expander(
            f"#{rank} — "
            f"{result['name']} — "
            f"{result['score']}% — "
            f"{icon} {recommendation}"
        ):

            # ------------------------------------------------
            # Error result
            # ------------------------------------------------

            if recommendation == "ERROR":

                st.error(
                    result["result"]
                )

                continue


            ai_result = result[
                "result"
            ]


            # ------------------------------------------------
            # Score + recommendation
            # ------------------------------------------------

            detail_col1, detail_col2 = st.columns(2)


            with detail_col1:

                st.metric(
                    "🎯 Match Score",
                    f"{result['score']}%"
                )


            with detail_col2:

                if recommendation == "SHORTLIST":

                    st.success(
                        "🟢 RECOMMENDATION: SHORTLIST"
                    )

                elif recommendation == "REJECT":

                    st.error(
                        "🔴 RECOMMENDATION: REJECT"
                    )

                else:

                    st.warning(
                        "🟡 RECOMMENDATION: REVIEW"
                    )


            # ------------------------------------------------
            # Parse AI sections
            # ------------------------------------------------

            matching_skills = get_section(
                ai_result,
                "MATCHING_SKILLS",
                [
                    "MISSING_SKILLS",
                    "RELEVANT_EXPERIENCE",
                    "POTENTIAL_CONCERNS",
                    "SUMMARY"
                ]
            )


            missing_skills = get_section(
                ai_result,
                "MISSING_SKILLS",
                [
                    "RELEVANT_EXPERIENCE",
                    "POTENTIAL_CONCERNS",
                    "SUMMARY"
                ]
            )


            experience = get_section(
                ai_result,
                "RELEVANT_EXPERIENCE",
                [
                    "POTENTIAL_CONCERNS",
                    "SUMMARY"
                ]
            )


            concerns = get_section(
                ai_result,
                "POTENTIAL_CONCERNS",
                [
                    "SUMMARY"
                ]
            )


            summary = get_section(
                ai_result,
                "SUMMARY",
                []
            )


            # ------------------------------------------------
            # Skills and experience
            # ------------------------------------------------

            left_col, right_col = st.columns(2)


            with left_col:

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


            with right_col:

                st.markdown(
                    "### ⚠️ Missing Skills"
                )

                if missing_skills:

                    st.markdown(
                        missing_skills
                    )

                else:

                    st.write(
                        "No missing skills identified."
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


            # ------------------------------------------------
            # Recruiter Summary
            # ------------------------------------------------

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
                    "No summary generated."
                )


            # ------------------------------------------------
            # AI Details
            # ------------------------------------------------
            # IMPORTANT:
            # This is NOT another expander.
            # Streamlit does not allow nested expanders.

            st.markdown(
                "### 🔧 AI Analysis Details"
            )

            st.code(
                ai_result,
                language="text"
            )


    # ========================================================
    # DISCLAIMER
    # ========================================================

    st.markdown("---")

    st.caption(
        "⚠️ AI-generated screening assistance only. "
        "Recruiters should review the original resumes "
        "and make employment decisions using appropriate "
        "human judgment. The system should not be used "
        "to make decisions based on protected characteristics."
    )