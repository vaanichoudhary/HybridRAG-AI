import os

from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Accept a plain "postgresql://" URL (what Neon gives you) and upgrade it to the
# "postgresql+psycopg://" form SQLAlchemy/langchain-postgres require, so you can
# paste Neon's connection string as-is.
_raw_db_url = os.getenv("DATABASE_URL", "")
if _raw_db_url.startswith("postgresql://"):
    DATABASE_URL = _raw_db_url.replace("postgresql://", "postgresql+psycopg://", 1)
else:
    DATABASE_URL = _raw_db_url
