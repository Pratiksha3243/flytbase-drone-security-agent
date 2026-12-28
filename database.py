import sqlite3
from pathlib import Path
import pandas as pd
from config import DB_PATH

def conn():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS frames (
        frame_id INTEGER PRIMARY KEY, timestamp TEXT, location TEXT, altitude_m REAL,
        latitude REAL, longitude REAL, description TEXT, objects TEXT, event_type TEXT, severity TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, location TEXT, severity TEXT, message TEXT, frame_id INTEGER)""")
        c.commit()

def save_frame(f):
    with conn() as c:
        c.execute("""INSERT OR REPLACE INTO frames VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (f["frame_id"],f["timestamp"],f["location"],f["altitude_m"],f["latitude"],f["longitude"],
         f["description"],", ".join(f["objects"]),f["event_type"],f["severity"]))
        c.commit()

def save_alert(a):
    with conn() as c:
        c.execute("INSERT INTO alerts(timestamp,location,severity,message,frame_id) VALUES (?,?,?,?,?)",
        (a["timestamp"],a["location"],a["severity"],a["message"],a["frame_id"]))
        c.commit()

def get_frames():
    with conn() as c: return pd.read_sql_query("SELECT * FROM frames ORDER BY timestamp", c)

def get_alerts():
    with conn() as c: return pd.read_sql_query("SELECT * FROM alerts ORDER BY timestamp DESC", c)

def search_frames(keyword="", start=None, end=None):
    q, p = "SELECT * FROM frames WHERE 1=1", []
    if keyword.strip():
        q += " AND (LOWER(objects) LIKE ? OR LOWER(description) LIKE ?)"
        p += [f"%{keyword.lower()}%", f"%{keyword.lower()}%"]
    if start: q += " AND timestamp >= ?"; p.append(start)
    if end: q += " AND timestamp <= ?"; p.append(end)
    q += " ORDER BY timestamp"
    with conn() as c: return pd.read_sql_query(q, c, params=p)

def clear_db():
    with conn() as c:
        c.execute("DELETE FROM frames"); c.execute("DELETE FROM alerts"); c.commit()
