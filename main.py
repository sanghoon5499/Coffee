import os
import psycopg2
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# Enable CORS for GitHub Pages and local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")
APP_API_KEY = os.getenv("APP_API_KEY")

class EspressoEntry(BaseModel):
    author: str
    roast_date: Optional[str] = None
    brew_date: Optional[str] = None
    rest_period: Optional[str] = None
    roaster: Optional[str] = None
    roast_level: Optional[str] = None
    beans: Optional[str] = None
    process: Optional[str] = None
    basket: Optional[str] = None
    boiler_pressure: Optional[float] = None
    grind_size: Optional[float] = None
    grind_speed: Optional[int] = None
    dose: Optional[float] = None
    output: Optional[float] = None
    ratio: Optional[float] = None
    preinfusion_time: Optional[int] = None
    overall_time: Optional[int] = None
    score: Optional[int] = None
    notes: Optional[str] = None

class PourOverEntry(BaseModel):
    author: str
    brewer: Optional[str] = None
    filter_type: Optional[str] = None
    roast_level: Optional[str] = None
    beans: Optional[str] = None
    grind_setting: Optional[float] = None
    dose: Optional[float] = None
    output_ml: Optional[int] = None
    bloom_time: Optional[int] = None
    num_pours: Optional[int] = None
    score: Optional[int] = None
    notes: Optional[str] = None

def get_db():
    return psycopg2.connect(DATABASE_URL)

@app.get("/")
def read_root():
    return {"message": "Coffee Tracker API is live"}

@app.post("/api/espresso")
def log_espresso(data: EspressoEntry, x_api_key: str = Header(None)):
    if x_api_key != APP_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO espresso_entries (
            author, roast_date, brew_date, rest_period, roaster, roast_level,
            beans, process, basket, boiler_pressure, grind_size, grind_speed,
            dose, output, ratio, preinfusion_time, overall_time, score, notes
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """, (
        data.author, data.roast_date or None, data.brew_date or None, data.rest_period,
        data.roaster, data.roast_level, data.beans, data.process, data.basket,
        data.boiler_pressure, data.grind_size, data.grind_speed, data.dose,
        data.output, data.ratio, data.preinfusion_time, data.overall_time,
        data.score, data.notes
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "success", "id": new_id}

@app.post("/api/pourover")
def log_pourover(data: PourOverEntry, x_api_key: str = Header(None)):
    if x_api_key != APP_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO pourover_entries (
            author, brewer, filter_type, roast_level, beans, grind_setting,
            dose, output_ml, bloom_time, num_pours, score, notes
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """, (
        data.author, data.brewer, data.filter_type, data.roast_level, data.beans,
        data.grind_setting, data.dose, data.output_ml, data.bloom_time,
        data.num_pours, data.score, data.notes
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "success", "id": new_id}