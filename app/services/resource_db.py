from __future__ import annotations
import sqlite3
from app.models.domain import Resource, Resources

def ensure_db(db_path: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS resources (
            name TEXT PRIMARY KEY,
            stack TEXT NOT NULL,
            level TEXT NOT NULL,
            availability TEXT NOT NULL,
            capacity_sp_per_sprint INTEGER NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()

def load_resources(db_path: str) -> Resources:
    ensure_db(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name, stack, level, availability, capacity_sp_per_sprint FROM resources")
    rows = cur.fetchall()
    conn.close()

    people = []
    for (name, stack, level, availability, cap) in rows:
        people.append(
            Resource(
                name=name,
                stack=[s.strip() for s in stack.split(",") if s.strip()],
                level=level,
                availability=availability,
                capacity_sp_per_sprint=int(cap),
            )
        )
    return Resources(people=people)
