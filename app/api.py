import json
import logging
from time import time
from typing import List, Optional

from fastapi import APIRouter, Query

from app.config import CACHE_TTL_SECONDS, DATA_FILE, MAX_RESULTS
from app.models import Workflow, WorkflowList

router = APIRouter()
logger = logging.getLogger(__name__)

_cache: dict[str, object] = {
    "workflows": [],
    "mtime": None,
    "loaded_at": 0.0,
}


def _needs_reload() -> bool:
    try:
        stat = DATA_FILE.stat()
    except FileNotFoundError:
        return True

    if _cache["mtime"] != stat.st_mtime:
        return True

    return (time() - float(_cache["loaded_at"])) > CACHE_TTL_SECONDS


def load_data() -> List[Workflow]:
    if not DATA_FILE.exists():
        return []

    if _needs_reload():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                raw = json.load(f)
            workflows = [Workflow(**item) for item in raw]
            stat = DATA_FILE.stat()
            _cache.update(workflows=workflows, mtime=stat.st_mtime, loaded_at=time())
        except Exception as exc:  # noqa: BLE001
            logger.warning("Failed to load workflows: %s", exc)
            return []

    return list(_cache.get("workflows", []))


def _score_workflow(workflow: Workflow) -> float:
    metrics = workflow.popularity_metrics
    views = metrics.views or 0
    likes = metrics.likes or 0
    comments = metrics.comments or 0
    replies = metrics.replies or 0
    contributors = metrics.contributors or 0
    search_volume = metrics.search_volume or 0
    trend = metrics.trend_percentage or 0.0

    return (
        views
        + likes * 8
        + comments * 3
        + replies * 5
        + contributors * 4
        + search_volume * 2
        + trend
    )


@router.get("/workflows", response_model=WorkflowList)
def get_workflows(
    platform: Optional[str] = Query(None, description="Filter by platform (YouTube, Forum, Google)"),
    country: Optional[str] = Query(None, description="Filter by country"),
    limit: int = Query(50, description="Max number of results"),
):
    workflows = load_data()
    limit = max(1, min(limit, MAX_RESULTS))
    
    if platform:
        workflows = [w for w in workflows if w.platform.lower() == platform.lower()]
        
    if country:
        workflows = [w for w in workflows if w.country.lower() == country.lower()]
        
    workflows.sort(key=_score_workflow, reverse=True)
    
    return WorkflowList(workflows=workflows[:limit], count=len(workflows[:limit]))

@router.get("/health")
def health_check():
    return {"status": "ok", "data_file_exists": os.path.exists(DATA_FILE)}
