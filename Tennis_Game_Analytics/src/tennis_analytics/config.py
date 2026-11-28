"""Project settings loaded from the private .env file."""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("SPORTRADAR_API_KEY", "").strip()
DATABASE_URL = f"sqlite:///{(PROJECT_ROOT / 'data' / 'tennis_analytics.db').as_posix()}"