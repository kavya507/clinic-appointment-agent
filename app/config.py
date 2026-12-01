import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def database_path() -> Path:
    configured = os.environ.get("CLINIC_DB_PATH", "data/clinic.db")
    path = Path(configured)
    if not path.is_absolute():
        path = ROOT / path
    return path