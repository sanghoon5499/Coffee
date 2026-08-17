import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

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

def verify_auth(x_api_key: str):
    if x_api_key != APP_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.get("/")
def read_root():
    return {"message": "Coffee Tracker API is live"}

# --- Espresso Endpoints ---

@app.get("/api/espresso")
def get_all_espresso(x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM espresso_entries ORDER BY brew_date DESC, id DESC LIMIT 100;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

@app.post("/api/espresso")
def create_espresso(data: EspressoEntry, x_api_key: str = Header(None)):
    verify_auth(x_api_key)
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
        data.author, data.roast_date or None, data.brew_date or None, data.rest_period or None,
        data.roaster or None, data.roast_level or None, data.beans or None, data.process or None,
        data.basket or None, data.boiler_pressure, data.grind_size, data.grind_speed,
        data.dose, data.output, data.ratio, data.preinfusion_time, data.overall_time,
        data.score, data.notes or None
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "success", "id": new_id}

@app.put("/api/espresso/{entry_id}")
def update_espresso(entry_id: int, data: EspressoEntry, x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE espresso_entries SET
            author = %s, roast_date = %s, brew_date = %s, rest_period = %s,
            roaster = %s, roast_level = %s, beans = %s, process = %s,
            basket = %s, boiler_pressure = %s, grind_size = %s, grind_speed = %s,
            dose = %s, output = %s, ratio = %s, preinfusion_time = %s,
            overall_time = %s, score = %s, notes = %s
        WHERE id = %s;
    """, (
        data.author, data.roast_date or None, data.brew_date or None, data.rest_period or None,
        data.roaster or None, data.roast_level or None, data.beans or None, data.process or None,
        data.basket or None, data.boiler_pressure, data.grind_size, data.grind_speed,
        data.dose, data.output, data.ratio, data.preinfusion_time, data.overall_time,
        data.score, data.notes or None, entry_id
    ))
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "updated", "id": entry_id}

@app.delete("/api/espresso/{entry_id}")
def delete_espresso(entry_id: int, x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM espresso_entries WHERE id = %s;", (entry_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "deleted", "id": entry_id}

# --- Pour Over Endpoints ---

@app.get("/api/pourover")
def get_all_pourover(x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM pourover_entries ORDER BY created_at DESC LIMIT 100;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

@app.post("/api/pourover")
def create_pourover(data: PourOverEntry, x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO pourover_entries (
            author, brewer, filter_type, roast_level, beans, grind_setting,
            dose, output_ml, bloom_time, num_pours, score, notes
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """, (
        data.author, data.brewer or None, data.filter_type or None, data.roast_level or None,
        data.beans or None, data.grind_setting, data.dose, data.output_ml,
        data.bloom_time, data.num_pours, data.score, data.notes or None
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "success", "id": new_id}

@app.put("/api/pourover/{entry_id}")
def update_pourover(entry_id: int, data: PourOverEntry, x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE pourover_entries SET
            author = %s, brewer = %s, filter_type = %s, roast_level = %s,
            beans = %s, grind_setting = %s, dose = %s, output_ml = %s,
            bloom_time = %s, num_pours = %s, score = %s, notes = %s
        WHERE id = %s;
    """, (
        data.author, data.brewer or None, data.filter_type or None, data.roast_level or None,
        data.beans or None, data.grind_setting, data.dose, data.output_ml,
        data.bloom_time, data.num_pours, data.score, data.notes or None, entry_id
    ))
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "updated", "id": entry_id}

@app.delete("/api/pourover/{entry_id}")
def delete_pourover(entry_id: int, x_api_key: str = Header(None)):
    verify_auth(x_api_key)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM pourover_entries WHERE id = %s;", (entry_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "deleted", "id": entry_id}