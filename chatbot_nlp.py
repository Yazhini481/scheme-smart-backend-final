import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load dataset
df = pd.read_csv("dataset/Schemes.csv")

# Combine important columns for NLP understanding
df["combined"] = (
    df["scheme_name"].fillna("") + " " +
    df["description_en"].fillna("") + " " +
    df["category"].fillna("") + " " +
    df["eligibility_en"].fillna("") + " " +
    df["required_documents_en"].fillna("")
)

# ✅ Tamil combined (NEW)
df["combined_ta"] = (
    df["scheme_name_tamil"].fillna("") + " " +
    df["description_ta"].fillna("")
)

# TF-IDF Vectorizer
vectorizer = TfidfVectorizer(stop_words="english")

# Convert scheme text into vectors
tfidf_matrix = vectorizer.fit_transform(df["combined"])


def get_chatbot_response(question):

    # ✅ Detect Tamil
    question_original = question
    question = question.lower().strip()
    is_tamil = any('\u0B80' <= ch <= '\u0BFF' for ch in question_original)

    # -------------------------
    # Greeting detection
    # -------------------------

    greetings = ["hi", "hello", "hey", "vanakkam", "ஹலோ"]

    if question in greetings:
        if is_tamil:
            return (
                "வணக்கம் 👋\n\n"
                "நான் SchemeSmart உதவியாளர்.\n\n"
                "நீங்கள் கேட்கலாம்:\n"
                "• மாணவர் திட்டங்கள்\n"
                "• விவசாய திட்டங்கள்\n"
                "• திட்ட தகுதி\n"
                "• தேவையான ஆவணங்கள்\n"
                "• விண்ணப்பிக்கும் முறை"
            )
        else:
            return (
                "Hello \n\n"
                "I'm the SchemeSmart Assistant.\n\n"
                "You can ask things like:\n"
                "• Student schemes\n"
                "• Farmer schemes\n"
                "• Eligibility for a scheme\n"
                "• Documents required\n"
                "• How to apply"
            )

    # -------------------------
    # Tamil keyword mapping
    # -------------------------

    if "மாணவர்" in question:
        question += " student education scholarship college"

    if "விவசாய" in question:
        question += " farmer agriculture crop irrigation subsidy"

    if "பெண்" in question or "பெண்கள்" in question:
        question += " women welfare empowerment"

    # -------------------------
    # English keyword support
    # -------------------------

    if "student" in question:
        question += " education scholarship college"

    if "farmer" in question:
        question += " agriculture crop irrigation subsidy farming"

    if "women" in question or "girl" in question:
        question += " women welfare empowerment"

    # -------------------------
    # Detect intent
    # -------------------------

    if "eligibility" in question:
        intent = "eligibility"
    elif "document" in question:
        intent = "documents"
    elif "apply" in question or "application" in question:
        intent = "application"
    else:
        intent = "general"

    # -------------------------
    # TF-IDF search
    # -------------------------

    query_vector = vectorizer.transform([question])
    similarity = cosine_similarity(query_vector, tfidf_matrix)
    scores = similarity.flatten()

    # Get top 3 matching schemes
    top_indices = scores.argsort()[-3:][::-1]
    top_schemes = df.iloc[top_indices]

    # -------------------------
    # Generate chatbot response
    # -------------------------

    response = ""

    if intent == "general":

        if is_tamil:
            response = "உங்களுக்கு உதவும் சில திட்டங்கள்:\n\n"
        else:
            response = "Here are some schemes you might find useful:\n\n"

        for i, scheme in enumerate(top_schemes.itertuples(), 1):

            if is_tamil:
                response += f"{i}. {scheme.scheme_name_tamil}\n"
                response += f"விளக்கம்: {scheme.description_ta}\n"
            else:
                response += f"{i}. {scheme.scheme_name}\n"
                response += f"Description: {scheme.description_en}\n"

            response += "-----------------------------\n\n"

    elif intent == "eligibility":

        scheme = top_schemes.iloc[0]

        if is_tamil:
            response = f"{scheme['scheme_name_tamil']} தகுதி:\n\n{scheme['eligibility_en']}"
        else:
            response = f"Eligibility for {scheme['scheme_name']}:\n\n{scheme['eligibility_en']}"

    elif intent == "documents":

        scheme = top_schemes.iloc[0]

        if is_tamil:
            response = f"{scheme['scheme_name_tamil']} ஆவணங்கள்:\n\n{scheme['required_documents_en']}"
        else:
            response = f"Documents required for {scheme['scheme_name']}:\n\n{scheme['required_documents_en']}"

    elif intent == "application":

        scheme = top_schemes.iloc[0]

        if is_tamil:
            response = f"{scheme['scheme_name_tamil']} விண்ணப்ப முறை:\n\n{scheme['application_process_en']}"
        else:
            response = f"How to apply for {scheme['scheme_name']}:\n\n{scheme['application_process_en']}\n\nOfficial link: {scheme['official_link']}"

    return response