import json
import os
from datetime import date
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from dataset_utils import (
    create_dataset, validate_dataset, get_best_slot,
    REQUIRED_COLUMNS, PLATFORMS, POST_TYPES
)

load_dotenv()

st.set_page_config(page_title="AI-25 Social Media Analyzer", page_icon="📊", layout="wide")
st.title("📊 Social Media Post Performance Analyzer")
st.write("Create a CSV dataset, upload post history, analyze engagement, and generate fresh content ideas.")
st.caption("AI-25 | Streamlit • Groq API • Pandas")

def get_api_key():
    try:
        secret = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret = ""
    return secret or os.getenv("GROQ_API_KEY", "")

def generate_ideas(data, best_slot):
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError("Groq API key not found. Add GROQ_API_KEY to Streamlit Secrets or your environment.")
    top10 = data.nlargest(10, "engagement_score")[[
        "platform", "post_type", "caption", "likes", "comments", "shares", "engagement_score"
    ]].to_dict(orient="records")
    prompt = f"""
You are a social media content analyst. Analyze the top-performing posts and create exactly
five original post ideas in a similar broad style. Never copy captions word-for-word.
The pandas-computed best posting slot is authoritative: {best_slot['best_time']}.
Every idea's best_time MUST exactly equal this string. Do not calculate or change it.
Return valid JSON only:
{{
 "caption_patterns": ["pattern 1", "pattern 2"],
 "ideas": [
  {{"platform":"Instagram","post_type":"Image","caption":"original caption","best_time":"{best_slot['best_time']}"}}
 ]
}}
Return exactly 5 ideas. platform must be Instagram, LinkedIn, or X.
post_type must be Image, Video, Carousel, or Text.
Each best_time must exactly equal "{best_slot['best_time']}".
TOP 10 POSTS:
{json.dumps(top10, ensure_ascii=False)}
"""
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        response_format={"type": "json_object"}
    )
    result = json.loads(response.choices[0].message.content)
    ideas = result.get("ideas")
    if not isinstance(ideas, list) or len(ideas) != 5:
        raise ValueError("AI must return exactly five ideas.")
    for idea in ideas:
        if idea.get("best_time") != best_slot["best_time"]:
            raise ValueError("AI best_time does not match the pandas-computed slot.")
        if idea.get("platform") not in PLATFORMS or idea.get("post_type") not in POST_TYPES:
            raise ValueError("AI returned an unsupported platform or post type.")
        if not idea.get("caption"):
            raise ValueError("AI returned an empty caption.")
    return result

tab_create, tab_analyze, tab_help = st.tabs(["🧩 Create Dataset", "📈 Analyze CSV", "ℹ️ Project Guide"])

with tab_create:
    st.subheader("Create your own social media dataset")
    st.write("Choose the number of posts and content types. The website creates a CSV that can be analyzed in the next tab.")
    c1, c2 = st.columns(2)
    with c1:
        row_count = st.number_input("Number of posts (minimum 100)", min_value=100, max_value=5000, value=120, step=20)
        chosen_platforms = st.multiselect("Platforms", PLATFORMS, default=PLATFORMS)
        start_date = st.date_input("Start date", value=date(2026, 1, 1))
    with c2:
        chosen_types = st.multiselect("Post types", POST_TYPES, default=POST_TYPES)
        end_date = st.date_input("End date", value=date(2026, 12, 1))
        seed = st.number_input("Random seed (same seed = same dataset)", min_value=1, max_value=999999, value=25)
    if st.button("✨ Generate Dataset", type="primary"):
        try:
            if not chosen_platforms or not chosen_types:
                raise ValueError("Select at least one platform and one post type.")
            if end_date < start_date:
                raise ValueError("End date must be on or after start date.")
            st.session_state["created_dataset"] = create_dataset(
                n_rows=int(row_count), platforms=chosen_platforms,
                post_types=chosen_types, start_date=str(start_date),
                end_date=str(end_date), seed=int(seed)
            )
            st.success(f"Successfully created {len(st.session_state['created_dataset'])} posts.")
        except Exception as exc:
            st.error(str(exc))
    if "created_dataset" in st.session_state:
        generated = st.session_state["created_dataset"]
        st.markdown("**Dataset preview**")
        st.dataframe(generated.head(15), use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download dataset as CSV",
            generated.to_csv(index=False).encode("utf-8"),
            file_name="social_posts.csv",
            mime="text/csv",
            type="primary"
        )
        if st.button("Analyze this generated dataset"):
            st.session_state["analyze_generated"] = True
            st.success("Dataset is ready. Open the Analyze CSV tab.")

with tab_analyze:
    st.subheader("Analyze your CSV dataset")
    st.write("Upload the CSV you created above, or analyze the generated dataset directly.")
    source_choice = st.radio("Choose dataset source", ["Use generated dataset", "Upload CSV file"], horizontal=True)
    frame = None
    if source_choice == "Use generated dataset":
        if "created_dataset" in st.session_state:
            frame = st.session_state["created_dataset"].copy()
            st.success(f"Using your generated dataset ({len(frame)} rows).")
        else:
            st.info("First create a dataset in the Create Dataset tab, or choose Upload CSV file.")
    else:
        uploaded = st.file_uploader("Upload social_posts.csv (minimum 100 rows)", type=["csv"], key="csv_upload")
        if uploaded is not None:
            try:
                frame = pd.read_csv(uploaded)
            except Exception as exc:
                st.error(f"Could not read CSV: {exc}")
    if frame is not None:
        try:
            data = validate_dataset(frame)
        except Exception as exc:
            st.error(f"Dataset validation failed: {exc}")
            data = None
        if data is not None:
            best = get_best_slot(data)
            a, b, c, d = st.columns(4)
            a.metric("Total posts", f"{len(data):,}")
            b.metric("Total engagements", f"{int(data['engagement_score'].sum()):,}")
            c.metric("Average engagement", f"{data['engagement_score'].mean():.1f}")
            d.metric("Best posting time", best["best_time"])
            st.caption(f"Best slot average: {best['avg_engagement']:.1f} engagements across {best['posts_in_slot']} post(s).")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Average engagement by platform**")
                st.bar_chart(data.groupby("platform")["engagement_score"].mean().sort_values(ascending=False))
            with col2:
                st.markdown("**Average engagement by post type**")
                st.bar_chart(data.groupby("post_type")["engagement_score"].mean().sort_values(ascending=False))
            st.markdown("**Top 10 performing posts**")
            top10 = data.nlargest(10, "engagement_score")[REQUIRED_COLUMNS + ["engagement_score"]]
            st.dataframe(top10, use_container_width=True, hide_index=True)
            st.download_button(
                "Download analyzed data (with engagement score)",
                data.to_csv(index=False).encode("utf-8"),
                "analyzed_social_posts.csv",
                "text/csv"
            )
            st.divider()
            st.markdown("### AI insights and five new post ideas")
            if st.button("🤖 Generate 5 AI post ideas", type="primary"):
                with st.spinner("Analyzing the top 10 posts with Groq..."):
                    try:
                        result = generate_ideas(data, best)
                        st.markdown("**Caption patterns**")
                        for pattern in result.get("caption_patterns", []):
                            st.write("• " + str(pattern))
                        st.markdown("**Generated ideas (JSON output)**")
                        st.json(result)
                        st.download_button(
                            "Download AI ideas as JSON",
                            json.dumps(result, indent=2),
                            "post_ideas.json",
                            "application/json"
                        )
                    except Exception as exc:
                        st.error(f"AI generation failed: {exc}")

with tab_help:
    st.subheader("How to use this project")
    st.markdown("""
    1. Open **Create Dataset**.
    2. Choose at least 100 posts, platforms, post types, and date range.
    3. Click **Generate Dataset** and download `social_posts.csv`.
    4. Open **Analyze CSV** and select the generated dataset or upload the CSV.
    5. Review engagement metrics, charts, best posting time, and top 10 posts.
    6. Add a Groq API key to generate five AI post ideas in JSON format.

    **CSV columns:** `post_id`, `platform`, `post_type`, `posted_at`, `caption`, `likes`, `comments`, `shares`.

    **Engagement score:** likes + comments + shares.

    **Important:** This project uses synthetic sample data unless you upload a real public dataset.
    Do not upload confidential or personal information.
    """)
