from __future__ import annotations
import sqlite3
from app.core.config import settings
from app.services.resource_db import ensure_db

SEED = [
    ("Amira", "python,fastapi,langgraph", "SENIOR", "FULL_TIME", 20),
    ("Mahdi", "python,backend,db", "SENIOR", "FULL_TIME", 18),
    ("Sana", "frontend,react,ui", "JUNIOR", "FULL_TIME", 14),
    ("Youssef", "devops,docker,ci", "SENIOR", "PART_TIME", 10),
]

def main():
    ensure_db(settings.db_path)
    conn = sqlite3.connect(settings.db_path)
    cur = conn.cursor()
    cur.executemany(
        "INSERT OR REPLACE INTO resources(name, stack, level, availability, capacity_sp_per_sprint) VALUES(?,?,?,?,?)",
        SEED,
    )
    conn.commit()
    conn.close()
    print("Seed OK:", settings.db_path)

if __name__ == "__main__":
    main()
