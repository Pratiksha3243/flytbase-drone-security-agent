import os
from dotenv import load_dotenv
load_dotenv()
APP_TITLE = "Drone Security Analyst"
DB_PATH = os.getenv("DB_PATH", "data/drone_security.db")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
