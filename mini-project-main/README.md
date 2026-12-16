# AI-25: Social Media Post Performance Analyzer

## About me
- **Name:** Mothil Kumar S
- **Course:** [ADD YOUR DEGREE AND DEPARTMENT]
- **Training:** SIST Phase 3 Technical Training

## Skills learned
- Data handling and analysis with pandas
- Building a web app with Streamlit
- Calling an LLM API (Groq) and validating its JSON output
- Writing and improving prompts
- Testing with pytest

## Portfolio contents
| Item | Location |
|---|---|
| AI mini-project | `app.py`, `dataset_utils.py` |
| Prompt templates | `prompts.md` |
| AI coding: bug found and fixed | `ai-coding/bug-fix.md` |
| Productivity samples | `productivity.md` |
| Reflection | `reflection.md` |

## Project features
- Create a synthetic dataset directly in the website (100–5,000 rows)
- Choose platforms, post types, date range, and random seed
- Preview and download a compatible `social_posts.csv`
- Analyze the generated dataset directly or upload any compatible CSV
- Validate required columns and data values
- Calculate engagement score, platform/type averages, top 10 posts, and best weekday/hour slot with pandas
- Generate five original post ideas and caption patterns using Groq
- Return AI ideas as JSON and allow downloading the result
- Verify every AI `best_time` exactly matches the pandas-computed slot
- Sends only the top 10 selected rows and columns to Groq, never the entire CSV

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP and open this folder in VS Code.
3. Open Terminal in VS Code and run:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

4. Browser opens the website. Use **Create Dataset** to create and download a CSV.
5. Use **Analyze CSV** to analyze the generated dataset or upload the CSV.

## Groq API key (only needed for AI idea generation)
Create a `.env` file in the project folder using `.env.example` as a template, or set the environment variable:

```powershell
$env:GROQ_API_KEY="your_actual_key"
```

For Streamlit Community Cloud, add `GROQ_API_KEY` in App settings -> Secrets. Never commit your API key to GitHub.

## CSV format
Required columns:
`post_id, platform, post_type, posted_at, caption, likes, comments, shares`

Allowed platforms: Instagram, LinkedIn, X.
Allowed post types: Image, Video, Carousel, Text.
Minimum rows: 100.

## Test
Run `pytest -q`. Tests cover dataset generation, CSV columns, row minimum, validation, and best-slot calculation.

## Responsible AI
Generated posts are suggestions and should be reviewed before publishing. Do not upload confidential or personal data. The included generator produces synthetic data, not real platform analytics.
