
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
KB_DIR = BASE_DIR / "knowledge_base"
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR/'te_support.db'}")
JWT_SECRET = os.getenv("JWT_SECRET", "CHANGE_THIS_SECRET_IN_PRODUCTION")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "480"))

CONFIDENCE_THRESHOLD = 0.58
CATEGORIES = [
    "Internet / Home Broadband","Mobile Internet","Billing / Payment",
    "Recharge","SIM / Line","Technical Support","Complaint / Service Quality"
]
ROLES = ["customer", "agent", "supervisor", "admin"]
