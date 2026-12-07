import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings:
    database_path: str = os.getenv("TASKFORGE_DATABASE", str(BASE_DIR / "backend" / "taskforge.db"))
    demo_email: str = os.getenv("TASKFORGE_DEMO_EMAIL", "demo@taskforge.dev")
    demo_password: str = os.getenv("TASKFORGE_DEMO_PASSWORD", "demo1234")
    demo_token: str = os.getenv("TASKFORGE_DEMO_TOKEN", "taskforge-demo-token")
    cors_origins: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "TASKFORGE_CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
