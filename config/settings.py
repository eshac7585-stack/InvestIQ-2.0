"""Central configuration for InvestIQ 2.0."""
from pathlib import Path
import hashlib
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "database"
ASSET_DIR = BASE_DIR / "assets"
DATASET_PATH = DATA_DIR / "New_Investment_Dataset.xlsx"
DB_PATH = DB_DIR / "investiq.sqlite3"
APP_NAME = "InvestIQ 2.0"
APP_TAGLINE = "Explore. Analyze. Protect. Invest."
# Classroom/demo accounts only. Replace with a proper identity provider before deployment.
DEMO_USERS = {"investor": hashlib.sha256("investiq123".encode()).hexdigest(), "admin": hashlib.sha256("admin123".encode()).hexdigest()}
COLORS = {"primary":"#7041C5","secondary":"#E85C9A","background":"#F8F5FF","surface":"#FFFFFF","accent":"#F1E9FF","text":"#292238","success":"#16865D","warning":"#D99432","danger":"#D94B64"}
