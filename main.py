import os
import psycopg2
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Allow requests from GitHub Pages or everywhere while testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")
APP_API_KEY = os.getenv("APP_API_KEY")

class EntryData(BaseModel):
    author: str
    s1: str = ""
    s2: str = ""
    s3: str = ""
    s4: str = ""
    s5: str = ""
    n1: int = 0
    n2: int = 0
    n3: int = 0
    n4: int = 0
    n5: int = 0
    n6: int = 0
    n7: int = 0
    n8: int = 0

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/")
def read_root():
    return {"message": "Coffee Tracker API is live"}

@app.post("/api/entries")
def create_entry(data: EntryData, x_api_key: str = Header(None)):
    if x_api_key != APP_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO entries (author, s1, s2, s3, s4, s5, n1, n2, n3, n4, n5, n6, n7, n8)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
        """,
        (
            data.author, data.s1, data.s2, data.s3, data.s4, data.s5,
            data.n1, data.n2, data.n3, data.n4, data.n5, data.n6, data.n7, data.n8
        )
    )
    new_id = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    conn.close()
    return {"status": "success", "id": new_id}

@app.get("/api/entries")
def list_entries(x_api_key: str = Header(None)):
    if x_api_key != APP_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("SELECT id, created_at, author, s1, s2, s3, s4, s5, n1, n2, n3, n4, n5, n6, n7, n8 FROM entries ORDER BY created_at DESC LIMIT 50;")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"entries": rows}