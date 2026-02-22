# SmartResume Generator

AI-powered resume builder that tailors an ATS-friendly Markdown resume using Google Gemini and Streamlit.

## Features
- Collects key candidate inputs (basics, summary, skills, experience, projects, education, achievements).
- Generates a single-page, scenario-aware resume (career services, placement agencies, freelancers, general roles).
- Adjustable generation settings (temperature, top-p, max tokens) and live Markdown preview with download.

## Prerequisites
- Python 3.9+
- Google Gemini API key with access to the `gemini-1.5-pro` model

## Setup
1. Create a virtual environment (optional but recommended).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your API key (do **not** commit it):
   - PowerShell (temporary):
     ```bash
     $env:GEMINI_API_KEY="your-key"
     ```
   - Or create a `.env` file in the project root:
     ```bash
     GEMINI_API_KEY=your-key
     ```

## Run
```bash
streamlit run app.py
```
Then open the local URL Streamlit prints (e.g., http://localhost:8501).

## Usage notes
- Provide concise, impact-focused bullets for experience and projects; the model will polish and format.
- If output is too creative, lower temperature; if too terse, raise it slightly.
- Keep sensitive data out of version control (API keys, personal info).
