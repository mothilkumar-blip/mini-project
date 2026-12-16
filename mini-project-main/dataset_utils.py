import random
import pandas as pd

REQUIRED_COLUMNS = [
    "post_id", "platform", "post_type", "posted_at",
    "caption", "likes", "comments", "shares"
]
PLATFORMS = ["Instagram", "LinkedIn", "X"]
POST_TYPES = ["Image", "Video", "Carousel", "Text"]

CAPTIONS = [
    "Small steps every day create big results. What goal are you working on? #growth #motivation",
    "Behind the scenes of our latest project. Which part do you like most? #teamwork #design",
    "Three tips to improve your workflow: plan, focus, review. Save this for later! #productivity",
    "We are excited to share our new launch. Tell us what you think! #newlaunch #community",
    "A quick guide to getting started with data analytics. What would you like to learn next? #data #learning",
    "Customer story: practical ideas that make a difference. Share your experience below. #customers",
    "Monday inspiration: keep learning and keep building. #career #skills",
    "Our weekend recap is here. Tag someone who should see this! #community #weekend",
    "Five lessons from our recent event. Which lesson matters most to you? #events #insights",
    "A closer look at the details behind the product. Discover more on our page. #product #innovation",
    "What is one skill you want to improve this month? Share below. #learning #goals",
    "A simple idea can make a big difference. Save this post for later. #ideas #inspiration"
]

def create_dataset(n_rows=120, platforms=None, post_types=None, start_date="2026-01-01",
                   end_date="2026-12-01", seed=25):
    """Create a reproducible synthetic social media post dataset."""
    if int(n_rows) < 100:
        raise ValueError("The dataset must contain at least 100 rows.")
    platforms = platforms or PLATFORMS
    post_types = post_types or POST_TYPES
    if not set(platforms).issubset(PLATFORMS) or not platforms:
        raise ValueError("Choose at least one supported platform.")
    if not set(post_types).issubset(POST_TYPES) or not post_types:
        raise ValueError("Choose at least one supported post type.")
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    if len(dates) == 0:
        raise ValueError("End date must be on or after start date.")
    rng = random.Random(int(seed))
    records = []
    for i in range(int(n_rows)):
        day = rng.choice(list(dates))
        hour = rng.choice([7, 8, 9, 11, 12, 14, 17, 18, 19, 20, 21])
        posted_at = day.replace(hour=hour, minute=rng.choice([0, 15, 30, 45]))
        likes = rng.randint(10, 1200)
        comments = rng.randint(0, max(1, likes // 6))
        shares = rng.randint(0, max(1, likes // 10))
        records.append({
            "post_id": f"POST{i+1:04d}",
            "platform": rng.choice(list(platforms)),
            "post_type": rng.choice(list(post_types)),
            "posted_at": posted_at.strftime("%Y-%m-%d %H:%M:%S"),
            "caption": rng.choice(CAPTIONS),
            "likes": likes,
            "comments": comments,
            "shares": shares
        })
    return pd.DataFrame(records, columns=REQUIRED_COLUMNS)

def validate_dataset(frame, minimum_rows=100):
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    if len(frame) < minimum_rows:
        raise ValueError(f"At least {minimum_rows} rows are required; found {len(frame)}.")
    data = frame[REQUIRED_COLUMNS].copy()
    for col in ["likes", "comments", "shares"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
        if data[col].isna().any() or (data[col] < 0).any():
            raise ValueError(f"'{col}' must contain non-negative numeric values.")
    data["posted_at"] = pd.to_datetime(data["posted_at"], errors="coerce")
    if data["posted_at"].isna().any():
        raise ValueError("'posted_at' contains invalid date/time values.")
    data["caption"] = data["caption"].fillna("").astype(str)
    data["platform"] = data["platform"].astype(str).str.strip()
    data["post_type"] = data["post_type"].astype(str).str.strip()
    if not set(data["platform"]).issubset(PLATFORMS):
        raise ValueError("platform must be Instagram, LinkedIn, or X.")
    if not set(data["post_type"]).issubset(POST_TYPES):
        raise ValueError("post_type must be Image, Video, Carousel, or Text.")
    data["engagement_score"] = data[["likes", "comments", "shares"]].sum(axis=1)
    data["day"] = data["posted_at"].dt.day_name()
    data["hour"] = data["posted_at"].dt.hour
    return data

def get_best_slot(data):
    grouped = (data.groupby(["day", "hour"], as_index=False)
               .agg(avg_engagement=("engagement_score", "mean"),
                    posts=("post_id", "count")))
    best = grouped.sort_values(
        ["avg_engagement", "posts", "day", "hour"],
        ascending=[False, False, True, True]
    ).iloc[0]
    hour = int(best["hour"])
    label = f"{hour % 12 or 12} {'AM' if hour < 12 else 'PM'}"
    return {
        "day": str(best["day"]),
        "hour": hour,
        "best_time": f"{best['day']} at {label}",
        "avg_engagement": float(best["avg_engagement"]),
        "posts_in_slot": int(best["posts"])
    }
