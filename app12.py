import os
from typing import Dict, List

import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

def get_api_key() -> str:
    # Prefer Streamlit secrets (for deployed apps), fall back to environment variables locally.
    secret_key = ""
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""
    env_key = os.getenv("GEMINI_API_KEY", "")
    return (secret_key or env_key).strip()

def clean_resume_text(text: str) -> str:
    cleaned_text = text.replace("[Add Email Address]", "[Your Email Address]")
    cleaned_text = cleaned_text.replace("[Add Phone Number]", "[Your Phone Number]")
    cleaned_text = cleaned_text.replace("[Add LinkedIn Profile URL (optional)]", "[Your LinkedIn URL (optional)]")
    cleaned_text = cleaned_text.replace("[University Name]", "[Your University Name]")
    cleaned_text = cleaned_text.replace("[Graduation Year]", "[Your Graduation Year]")
    return cleaned_text

def extract_response_text(response) -> str:
    if hasattr(response, "text") and response.text:
        return response.text
    try:
        candidate = response.candidates[0]
        part = candidate.content.parts[0]
        return getattr(part, "text", str(part))
    except Exception:
        return ""

def build_prompt(data: Dict[str, str], scenario: str) -> str:
    skills_block = "\n- ".join([skill.strip() for skill in data.get("skills", "").split(",") if skill.strip()])
    experiences_block = "\n- ".join([line.strip() for line in data.get("experiences", "").split("\n") if line.strip()])
    projects_block = "\n- ".join([line.strip() for line in data.get("projects", "").split("\n") if line.strip()])
    education_block = "\n- ".join([line.strip() for line in data.get("education", "").split("\n") if line.strip()])
    achievements_block = "\n- ".join([line.strip() for line in data.get("achievements", "").split("\n") if line.strip()])

    prompt = f"""You are an expert resume writer crafting ATS-friendly, concise resumes in Markdown. Tailor to the scenario: {scenario}.
Generate a single-page resume. Do not invent facts; if information is missing, leave a clear placeholder in square brackets.

Candidate details:
- Name: {data.get('name', '[Name]')}
- Job title target: {data.get('job_title', '[Target Role]')}
- Location: {data.get('location', '[City, Country]')}
- Email: {data.get('email', '[Email]')}
- Phone: {data.get('phone', '[Phone]')}
- LinkedIn: {data.get('linkedin', '[LinkedIn URL]')}
- Portfolio: {data.get('portfolio', '[Portfolio URL]')}

Profile summary:
{data.get('summary', '[2-3 line summary]')}

Skills:
- {skills_block or '[Skill 1]\n- [Skill 2]'}

Experience (most recent first):
- {experiences_block or '[Role | Company | Dates]\n  • [Impact metric]'}

Projects:
- {projects_block or '[Project | Tech]\n  • [Result]'}

Education:
- {education_block or '[Degree, School, Graduation Year]'}

Achievements:
- {achievements_block or '[Certifications, awards, publications]'}

Formatting rules:
- Use Markdown with clear headings and bullet lists; no code fences.
- Start with the candidate name as a top heading.
- Keep bullet points action- and impact-oriented.
- Prefer numbers and outcomes over responsibilities.
- Keep total length under 1,024 tokens.
"""
    return prompt

def generate_resume(api_key: str, prompt: str, temperature: float, top_p: float, max_tokens: int) -> str:
    genai.configure(api_key=api_key)
    generation_config = {
        "temperature": temperature,
        "top_p": top_p,
        "top_k": 40,
        "max_output_tokens": max_tokens,
        "response_mime_type": "text/plain",
    }

    model = genai.GenerativeModel(
        model_name="gemini-1.5-pro",
        generation_config=generation_config,
        system_instruction="Produce polished, ATS-friendly resumes in Markdown without code fences."
    )
    response = model.generate_content(prompt)
    text = extract_response_text(response)
    return clean_resume_text(text)

def main():
    st.set_page_config(page_title="SmartResume Generator", page_icon="📄", layout="wide")
    st.title("SmartResume Generator")
    st.caption("Generate tailored, ATS-friendly resumes powered by Gemini.")

    api_key = get_api_key()
    with st.sidebar:
        st.subheader("Generation settings")
        st.markdown("Temperature controls creativity; lower is safer.")
        temperature = st.slider("Temperature", min_value=0.0, max_value=1.5, value=0.9, step=0.1)
        top_p = st.slider("Top-p", min_value=0.1, max_value=1.0, value=0.95, step=0.05)
        max_tokens = st.slider("Max output tokens", min_value=256, max_value=2048, value=900, step=64)
        scenario = st.selectbox(
            "Target scenario",
            [
                "University career services",
                "Job placement agency",
                "Freelancer / gig worker",
                "General corporate role",
            ],
        )

    with st.form("resume_form"):
        st.subheader("Candidate basics")
        col1, col2, col3 = st.columns(3)
        with col1:
            name = st.text_input("Full name", placeholder="Alex Doe")
            job_title = st.text_input("Target job title", placeholder="Data Analyst")
            location = st.text_input("Location", placeholder="Austin, TX")
        with col2:
            email = st.text_input("Email", placeholder="you@example.com")
            phone = st.text_input("Phone", placeholder="+1 555 123 4567")
            linkedin = st.text_input("LinkedIn URL", placeholder="https://linkedin.com/in/you")
        with col3:
            portfolio = st.text_input("Portfolio / GitHub", placeholder="https://github.com/you")
            summary = st.text_area("Short summary", placeholder="Data analyst with 3+ years turning messy data into decisions.", height=80)

        st.subheader("Details")
        skills = st.text_input("Skills (comma-separated)", placeholder="SQL, Python, Tableau, A/B testing")
        experiences = st.text_area("Experience (one bullet per line)", placeholder="Senior Analyst | XYZ | 2022-Now\n- Cut churn 8% by building survival model\n- Automated weekly reporting saving 5 hrs/week", height=140)
        projects = st.text_area("Projects (one bullet per line)", placeholder="Pricing dashboard | Python, Streamlit | Reduced pricing cycle 20%", height=100)
        education = st.text_area("Education (one bullet per line)", placeholder="B.S. Computer Science, State University, 2023", height=80)
        achievements = st.text_area("Achievements / Certifications", placeholder="AWS Certified Cloud Practitioner | 2024", height=80)

        submitted = st.form_submit_button("Generate resume", type="primary")

    if submitted:
        if not api_key:
            st.error("Server configuration error: GEMINI_API_KEY not found. Set it in environment variables or Streamlit secrets.")
            st.stop()

        data = {
            "name": name,
            "job_title": job_title,
            "location": location,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "portfolio": portfolio,
            "summary": summary,
            "skills": skills,
            "experiences": experiences,
            "projects": projects,
            "education": education,
            "achievements": achievements,
        }
        prompt = build_prompt(data, scenario)

        with st.spinner("Crafting your resume..."):
            try:
                resume_md = generate_resume(api_key, prompt, temperature, top_p, max_tokens)
            except Exception as exc:
                st.error(f"Generation failed: {exc}")
                return

        if not resume_md.strip():
            st.warning("No content returned. Try lowering temperature or adding more details.")
            return

        st.success("Resume ready")
        st.markdown(resume_md)
        st.download_button(
            label="Download Markdown",
            data=resume_md,
            file_name="smart_resume.md",
            mime="text/markdown",
        )

if __name__ == "__main__":
    main()