# 🤖 AI Recruitment Assistant

### AI-Powered Candidate Screening for Recruitment Agencies

An AI-powered recruitment application designed to help recruitment agencies and HR teams streamline candidate screening.

Recruiters can enter a job description, upload multiple candidate resumes in PDF format, or paste resume text directly. The application uses AI to analyze and compare candidates against the job requirements.

## ✨ Key Features

- **Job Description Input:** Enter the job description and required skills.
- **Multiple Resume Upload:** Upload multiple candidate resumes in PDF format.
- **Manual Resume Input:** Paste individual resume text directly.
- **AI-Powered Screening:** Analyze candidate resumes against job requirements.
- **Candidate Comparison:** Compare candidates based on their relevance to the job description.
- **Candidate Ranking:** Identify and rank suitable candidates using AI.

## 🛠️ Technology Stack

- Python
- Streamlit
- Google Gemini API (Google GenAI SDK)
- PyPDF
- Python-dotenv

## 📁 Project Structure

```text
ai-recruitment-assistant/
│
├── app.py
├── app_v1_1_1_working.py
├── app_v1_1_working.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-recruitment-assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows:
```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your Google Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual API key to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🎯 Project Objective

The goal of this project is to reduce repetitive manual resume-screening work and help recruitment professionals identify potentially suitable candidates more efficiently.
Recruiters can upload multiple PDF resumes or paste one resume manually.

## 👩‍💻 Developer

**Navneeta Sinha**

Python | FastAPI | Streamlit | AI Automation | API Integration

