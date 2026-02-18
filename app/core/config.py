from __future__ import annotations

from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os

load_dotenv()


class Settings(BaseModel):
    api_key: str = Field(default_factory=lambda: os.getenv("PMO_API_KEY", "change-me"))
    db_path: str = Field(default_factory=lambda: os.getenv("DB_PATH", "data/resources.db"))

    sprint_length_days: int = Field(default_factory=lambda: int(os.getenv("SPRINT_LENGTH_DAYS", "10")))
    team_velocity_sp_per_sprint: int = Field(default_factory=lambda: int(os.getenv("TEAM_VELOCITY_SP_PER_SPRINT", "40")))
    start_date: str = Field(default_factory=lambda: os.getenv("START_DATE", "2026-02-18"))

    max_raw_text_chars: int = Field(default_factory=lambda: int(os.getenv("MAX_RAW_TEXT_CHARS", "60000")))


settings = Settings()
