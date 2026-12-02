import sqlite3
from pathlib import Path
from datetime import datetime
import pandas as pd

DB_PATH = Path("data") / "skillbridge.db"

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                resume_filename TEXT,
                overall_score REAL,
                skill_score REAL,
                semantic_score REAL,
                experience_score REAL,
                matched_count INTEGER,
                missing_count INTEGER,
                job_description TEXT
            )
        """)

def save_analysis(filename, job_description, result):
    with _connect() as conn:
        conn.execute("""
            INSERT INTO analyses
            (created_at, resume_filename, overall_score, skill_score,
             semantic_score, experience_score, matched_count, missing_count,
             job_description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            filename,
            result["overall_score"],
            result["skill_score"],
            result["semantic_score"],
            result["experience_score"],
            len(result["matched_skills"]),
            len(result["missing_skills"]),
            job_description[:1000]
        ))

def get_history():
    init_db()
    with _connect() as conn:
        df = pd.read_sql_query("""
            SELECT created_at AS 'Date',
                   resume_filename AS 'Resume',
                   overall_score AS 'Overall match (%)',
                   skill_score AS 'Skill coverage (%)',
                   semantic_score AS 'Semantic similarity (%)',
                   experience_score AS 'Experience relevance (%)',
                   matched_count AS 'Matched skills',
                   missing_count AS 'Missing skills'
            FROM analyses ORDER BY id DESC
        """, conn)
    return df
