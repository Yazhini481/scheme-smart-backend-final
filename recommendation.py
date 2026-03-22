import sqlite3
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from db import DB_PATH

# Connect to DB and load schemes
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("SELECT * FROM schemes", conn)
conn.close()

# Combine important columns
df["combined"] = (
    df["description_en"].fillna("") + " " +
    df["category"].fillna("") + " " +
    df["eligibility_en"].fillna("") + " " +
    df["required_documents_en"].fillna("")
)

# TF-IDF
vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = vectorizer.fit_transform(df["combined"])


def normalize_user_profile(user_profile):

    occupation = user_profile.get("occupation", "").lower()
    gender = user_profile.get("gender", "").lower()
    income = user_profile.get("income", "").lower()
    age = int(user_profile.get("age", 0))

    # Gender normalize
    if gender in ["female", "girl", "woman"]:
        gender = "woman"
    elif gender in ["male", "boy", "man"]:
        gender = "man"

    # Income normalize
    if income in ["<1l", "less_than_1l", "low"]:
        income = "low income"
    elif income in ["1l_2l", "medium"]:
        income = "medium income"
    elif income in ["above_5l", "high"]:
        income = "high income"

    # Keywords
    keywords = ""

    if occupation == "farmer":
        keywords = "agriculture crop irrigation subsidy farming land"

    elif occupation == "student":
        if age >= 17:
            keywords = "college university scholarship higher education laptop stipend"
        else:
            keywords = "school student books uniform mid day meal"

    elif occupation in ["employee", "worker", "working"]:
        keywords = "job employment salary skill training livelihood"

    elif occupation == "homemaker":
        keywords = "family household women support scheme"

    elif occupation == "retired":
        keywords = "pension senior citizen welfare"

    return f"{occupation} {gender} {income} {keywords}"


def recommend_schemes(user_profile, top_n=5):

    user_text = normalize_user_profile(user_profile)
    user_vector = vectorizer.transform([user_text])

    similarity = cosine_similarity(user_vector, tfidf_matrix)
    scores = similarity.flatten()

    df["score"] = (scores * 100).round(2)

    age = int(user_profile.get("age", 0))

    # ✅ FILTER WRONG SCHEMES
    if age >= 17:
        df_filtered = df[
            ~df["combined"].str.contains("school|uniform|mid day meal", case=False, na=False)
        ]
    else:
        df_filtered = df

    top_schemes = df_filtered.sort_values(by="score", ascending=False).head(top_n)

    return top_schemes[
        [
            "scheme_id",
            "scheme_name",
            "scheme_name_tamil",
            "description_en",
            "description_ta",
            "eligibility_en",
            "eligibility_ta",
            "required_documents_en",
            "application_process_en",
            "official_link",
            "score",
        ]
    ].to_dict(orient="records")