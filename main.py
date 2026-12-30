#holds your FastAPI code.
import os #lets python read environment variables 
import psycopg #the postgres driver
from fastapi import FastAPI
import httpx #lets python make web requests 
from statistics import mean
from psycopg.rows import dict_row 
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # runs once, when the app starts
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_temps (
                day DATE PRIMARY KEY,
                min_c REAL,
                avg_c REAL,
                max_c REAL
            )
        """)
    yield

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["http://localhost:5173"], #for frontend access
    allow_methods=["*"] #for GET, POST, etc.
)

@app.get("/")
def root():
    return {"message": "API is running"}

@app.get("/weather")
def get_weather():
    response = httpx.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": 33.45,      # Phoenix
            "longitude": -112.07,
            "hourly": "temperature_2m",
            "past_days": 7,
            "forecast_days": 0,
            "timezone": "auto",     # use the city's local time
        }, 
        timeout=10,
    )
    response.raise_for_status() #error for failed response and not treating it as good data
    hourly = response.json()["hourly"]

    days = {}

    #group temp and date
    for time, temp in zip(hourly["time"], hourly["temperature_2m"]):
        if temp is not None:
            days.setdefault(time[:10], []).append(temp)

    #summary per date
    results = []
    for day, temps in days.items():
        results.append({
            "day": day,
            "min_c": min(temps),
            "avg_c": round(mean(temps), 1),
            "max_c": max(temps),
        })
    return results

@app.post("/ingest")
def ingest():
    rows = get_weather()

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        for row in rows:
            #each %(name)s is filled from the matching key in row
            conn.execute("""
                INSERT INTO daily_temps (day, min_c, avg_c, max_c)
                VALUES (%(day)s, %(min_c)s, %(avg_c)s, %(max_c)s)
                ON CONFLICT (day) DO UPDATE SET
                    min_c = EXCLUDED.min_c,
                    avg_c = EXCLUDED.avg_c,
                    max_c = EXCLUDED.max_c
            """, row)
    return {"days_saved": len(rows)}

@app.get("/temps")
def get_temps():
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        return conn.execute("SELECT * FROM daily_temps ORDER by day").fetchall()

@app.get("/summary")
def get_summary():
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        return conn.execute("""
            SELECT COUNT(*) AS days, 
                    MIN(min_c) AS coldest, 
                    MAX(max_c) as hottest, 
                    ROUND(AVG(avg_c)::numeric, 1)::float AS average
            FROM daily_temps
        """).fetchone()