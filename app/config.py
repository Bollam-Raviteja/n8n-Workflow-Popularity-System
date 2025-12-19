from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "workflows.json"

REQUEST_TIMEOUT = 8
REQUEST_RETRIES = 3
CACHE_TTL_SECONDS = 60
MAX_RESULTS = 200
DEFAULT_COUNTRY = "Global"
