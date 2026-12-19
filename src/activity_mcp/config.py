from pathlib import Path
RETENTION_DAYS = 30
CLEANUP_INTERVAL_SEC = 3600

DB_PATH = Path.home() / ".activity_mcp" / "activity.db"
SAMPLE_INTERVAL_SEC = 2
TOP_TITLES_PER_APP = 5
MIN_MINUTES = 1
MAX_MINUTES = 1440  # 24 hours