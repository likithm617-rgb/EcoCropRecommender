import sqlite3
from datetime import datetime
import pandas as pd

DB_NAME = "farm_records.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS farmers (
            mobile TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            village TEXT NOT NULL,
            registered_at TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS crop_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            farmer_name TEXT NOT NULL,
            mobile TEXT NOT NULL,
            village TEXT NOT NULL,
            language TEXT NOT NULL,
            input_mode TEXT NOT NULL,
            soil_summary TEXT NOT NULL,
            recommended_crop TEXT NOT NULL,
            confidence REAL NOT NULL,
            eco_score INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def register_farmer(name, mobile, village):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT mobile FROM farmers WHERE mobile = ?", (mobile,))
    if c.fetchone():
        conn.close()
        return False
    c.execute(
        "INSERT INTO farmers (mobile, name, village, registered_at) VALUES (?, ?, ?, ?)",
        (mobile, name, village, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()
    return True

def get_farmer(mobile):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT mobile, name, village FROM farmers WHERE mobile = ?", (mobile,))
    row = c.fetchone()
    conn.close()
    if row:
        return {"mobile": row[0], "name": row[1], "village": row[2]}
    return None

def log_crop_check(farmer_name, mobile, village, language, input_mode, soil_summary, recommended_crop, confidence, eco_score):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        INSERT INTO crop_logs (timestamp, farmer_name, mobile, village, language, input_mode, soil_summary, recommended_crop, confidence, eco_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        farmer_name, mobile, village, language, input_mode,
        soil_summary, recommended_crop, round(confidence, 2), eco_score
    ))
    conn.commit()
    conn.close()

def get_all_logs_df():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM crop_logs ORDER BY id DESC", conn)
    conn.close()
    return df

def get_all_farmers_df():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM farmers ORDER BY registered_at DESC", conn)
    conn.close()
    return df
