"""Sanity-check .env without printing secrets."""
from pathlib import Path
import os
from dotenv import load_dotenv

root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")
login = os.getenv("DATAFORSEO_LOGIN") or ""
password = os.getenv("DATAFORSEO_PASSWORD") or ""

print("LOGIN set:", bool(login.strip()))
print("LOGIN length:", len(login.strip()))
print("LOGIN has spaces:", " " in login.strip())
print("LOGIN looks like email:", "@" in login)
print("PASSWORD set:", bool(password.strip()))
print("PASSWORD length:", len(password.strip()))
print("PASSWORD outer whitespace:", password != password.strip() if password else False)
print("LOGIN wrapped in quotes:", login.strip()[:1] in "\"'")
print("PASSWORD wrapped in quotes:", password.strip()[:1] in "\"'")
print("LOCATION:", os.getenv("DATAFORSEO_LOCATION_CODE"))
print("LANGUAGE:", os.getenv("DATAFORSEO_LANGUAGE_CODE"))
