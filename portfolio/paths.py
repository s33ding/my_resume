"""Repository locations shared by every module."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CERTIFICATES_DIR = ROOT / "my_certificates"
CSV_PATH = CERTIFICATES_DIR / "learning_records" / "accomplishments.csv"
