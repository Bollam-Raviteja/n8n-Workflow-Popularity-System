import sys
import os
import json
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services import fetch_youtube_workflows, fetch_discourse_workflows, fetch_google_trends_workflows
from app.models import Workflow
from app.config import DATA_FILE

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("update.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("n8n-updater")


def _dedupe_workflows(workflows: list[Workflow]) -> list[Workflow]:
    unique: list[Workflow] = []
    seen: set[tuple[str, str]] = set()

    for wf in workflows:
        key = ((wf.url or wf.workflow).lower(), wf.platform.lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append(wf)

    return unique

def update_data():
    logger.info("Starting data update...")
    
    all_workflows = []
    
    # YouTube
    try:
        logger.info("Fetching YouTube workflows...")
        yt_workflows = fetch_youtube_workflows(limit=20)
        logger.info(f"Fetched {len(yt_workflows)} YouTube workflows")
        all_workflows.extend(yt_workflows)
    except Exception as e:
        logger.error(f"YouTube fetch failed: {e}")

    # Discourse
    try:
        logger.info("Fetching Discourse workflows...")
        dc_workflows = fetch_discourse_workflows(limit=20)
        logger.info(f"Fetched {len(dc_workflows)} Discourse workflows")
        all_workflows.extend(dc_workflows)
    except Exception as e:
        logger.error(f"Discourse fetch failed: {e}")

    # Google Trends
    try:
        logger.info("Fetching Google Trends workflows...")
        gt_workflows = fetch_google_trends_workflows(limit=20)
        logger.info(f"Fetched {len(gt_workflows)} Google Trends workflows")
        all_workflows.extend(gt_workflows)
    except Exception as e:
        logger.error(f"Google Trends fetch failed: {e}")
        
    all_workflows = _dedupe_workflows(all_workflows)
    logger.info("After deduplication: %d workflows", len(all_workflows))

    # Save to JSON
    try:
        # Convert Pydantic models to dicts
        data = [w.dict() for w in all_workflows]

        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with DATA_FILE.open('w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        logger.info(f"Successfully saved {len(data)} workflows to {DATA_FILE}")
    except Exception as e:
        logger.error(f"Failed to save data: {e}")

if __name__ == "__main__":
    update_data()
