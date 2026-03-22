from fastapi import FastAPI  
import pandas as pd  
from pydantic import BaseModel  
from recommendation import recommend_schemes  
from fastapi.middleware.cors import CORSMiddleware  
from chatbot_nlp import get_chatbot_response  
from db import init_db, DB_PATH  
import sqlite3  
from fastapi.middleware.cors import CORSMiddleware

init_db()  

app = FastAPI()  
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Load dataset  
df = pd.read_csv("dataset/Schemes.csv")  


class UserProfile(BaseModel):  
    age: int  
    gender: str  
    occupation: str  
    income: str  


# ✅ NEW: Full user model for DB
class User(BaseModel):
    name: str
    email: str
    age: int
    gender: str
    income: str
    occupation: str
    city: str
    caste: str


# Home route  
@app.get("/")  
def home():  
    return {"message": "SchemeSmart API Running"}  


# Get all schemes (for Home Page)  
@app.get("/schemes")  
def get_schemes():  
    return df.to_dict(orient="records")  


# Get single scheme details  
@app.get("/scheme/{scheme_id}")  
def get_scheme(scheme_id: int):  

    scheme = df[df["scheme_id"] == scheme_id]  

    if scheme.empty:  
        return {"error": "Scheme not found"}  

    return scheme.to_dict(orient="records")[0]  


# ML Recommendation API  
@app.post("/recommend")  
def recommend(profile: UserProfile):  

    results = recommend_schemes(profile.dict())  

    return results  


# ✅ NEW: Save user to DB
@app.post("/save-user")
def save_user(user: User):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO users 
        (name, email, age, gender, income, occupation, city, caste)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user.name,
        user.email,
        user.age,
        user.gender,
        user.income,
        user.occupation,
        user.city,
        user.caste
    ))

    conn.commit()
    conn.close()

    return {"message": "User saved successfully"}


@app.get("/compare")  
def compare_schemes(scheme1: int, scheme2: int):  

    s1 = df[df["scheme_id"] == scheme1]  
    s2 = df[df["scheme_id"] == scheme2]  

    if s1.empty or s2.empty:  
        return {"error": "One or both schemes not found"}  

    s1 = s1.iloc[0]  
    s2 = s2.iloc[0]  

    comparison = {  
        "Scheme 1": s1["scheme_name"],  
        "Scheme 2": s2["scheme_name"],  

        "Category": {  
            "Scheme 1": s1["category"],  
            "Scheme 2": s2["category"]  
        },  

        "Eligibility": {  
            "Scheme 1": s1["eligibility_en"],  
            "Scheme 2": s2["eligibility_en"]  
        },  

        "Required Documents": {  
            "Scheme 1": s1["required_documents_en"],  
            "Scheme 2": s2["required_documents_en"]  
        },  

        "Application Process": {  
            "Scheme 1": s1["application_process_en"],  
            "Scheme 2": s2["application_process_en"]  
        },  

        "Official Link": {  
            "Scheme 1": s1["official_link"],  
            "Scheme 2": s2["official_link"]  
        }  
    }  

    return comparison  


@app.post("/document-check")  
def document_check(data: dict):  
    scheme_id = data.get("scheme_id")  
    provided_docs = [doc.lower() for doc in data.get("documents", [])]  

    scheme = df[df["scheme_id"] == scheme_id]  
    if scheme.empty:  
        return {"error": "Scheme not found"}  

    required_docs = scheme.iloc[0]["required_documents_en"].split(";")  
    required_docs = [doc.strip().lower() for doc in required_docs]  

    missing_docs = [doc for doc in required_docs if doc not in provided_docs]  
    readiness_score = round(((len(required_docs) - len(missing_docs)) / len(required_docs)) * 100, 2) if required_docs else 0  

    return {  
        "required_documents": required_docs,  
        "provided_documents": provided_docs,  
        "missing_documents": missing_docs,  
        "readiness_score": readiness_score  
    }  


bookmarks = {}  


@app.post("/bookmark")  
def add_bookmark(data: dict):  
    user = data.get("user_email")  
    scheme_id = data.get("scheme_id")  
    if user not in bookmarks:  
        bookmarks[user] = []  
    if scheme_id not in bookmarks[user]:  
        bookmarks[user].append(scheme_id)  
    return {"message": "Bookmarked successfully", "bookmarks": bookmarks[user]}  


@app.get("/bookmarks/{user_email}")  
def get_bookmarks(user_email: str):  
    user_bookmarks = bookmarks.get(user_email, [])  
    schemes = df[df["scheme_id"].isin(user_bookmarks)]  
    return schemes.to_dict(orient="records")  


@app.delete("/bookmark")  
def remove_bookmark(data: dict):  
    user = data.get("user_email")  
    scheme_id = data.get("scheme_id")  
    if user in bookmarks and scheme_id in bookmarks[user]:  
        bookmarks[user].remove(scheme_id)  
    return {"message": "Bookmark removed", "bookmarks": bookmarks.get(user, [])}  


@app.post("/chatbot")  
def chatbot(data: dict):  
    question = data.get("question")  
    answer = get_chatbot_response(question)  
    return {"answer": answer}  


app.add_middleware(  
    CORSMiddleware,  
    allow_origins=["*"],  
    allow_credentials=True,  
    allow_methods=["*"],  
    allow_headers=["*"],  
)
