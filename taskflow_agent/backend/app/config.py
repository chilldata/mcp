import os
from pathlib import Path

from dotenv import load_dotenv

# 프로젝트 루트의 .env 를 읽는다 (taskflow_mcp/.env)
ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://taskflow:taskflow@localhost:5434/taskflow"
)
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

# POST /agent/chat 에서 run_agent 응답을 기다리는 최대 시간(초)
AGENT_TIMEOUT_SECONDS = float(os.getenv("AGENT_TIMEOUT_SECONDS", "60"))
