"""Central configuration. Secrets come from environment variables / .env only."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DATA_FILE = ROOT / "data" / "students.csv"

# Load .env if python-dotenv is installed (optional).
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL = os.getenv("MODEL", "openai/gpt-oss-120b")

# Estimated prices in USD per 1 million tokens. EDIT these to match the
# current price list of the model you use (defaults = Groq openai/gpt-oss-120b list price; check groq.com/pricing).
PRICE_INPUT_PER_M = float(os.getenv("PRICE_INPUT_PER_M", "0.15"))
PRICE_OUTPUT_PER_M = float(os.getenv("PRICE_OUTPUT_PER_M", "0.60"))

PASS_MARK = 60
GRADE_SCALE = [(90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F")]
SUBJECTS = ["math", "programming", "physics", "english"]
TOP_K = 3  # number of document chunks retrieved per question
