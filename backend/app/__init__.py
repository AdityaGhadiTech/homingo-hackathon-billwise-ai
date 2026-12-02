from pathlib import Path
from dotenv import load_dotenv

# Load project-level configuration before importing database/security modules.
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
