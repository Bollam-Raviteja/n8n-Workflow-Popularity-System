import logging
from typing import List

import requests
from requests.adapters import HTTPAdapter, Retry

from app.config import DEFAULT_COUNTRY, REQUEST_RETRIES, REQUEST_TIMEOUT
from app.models import PopularityMetrics, Workflow

logger = logging.getLogger(__name__)


def _build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=REQUEST_RETRIES,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({"User-Agent": "n8n-popularity-bot"})
    return session


def fetch_discourse_workflows(limit: int = 20) -> List[Workflow]:
    limit = max(1, limit)
    workflows: list[Workflow] = []
    url = "https://community.n8n.io/search.json"
    params = {
        "q": "workflow",
        "order": "views",
    }

    try:
        session = _build_session()
        response = session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        topics = data.get("topics", [])

        for topic in topics:
            if len(workflows) >= limit:
                break

            title = topic.get("title")
            views = topic.get("views", 0)
            likes = topic.get("like_count", 0)
            replies = max(topic.get("posts_count", 0) - 1, 0)
            contributors = topic.get("participant_count", 0)

            slug = topic.get("slug")
            topic_id = topic.get("id")
            topic_url = f"https://community.n8n.io/t/{slug}/{topic_id}"

            metrics = PopularityMetrics(
                views=views,
                likes=likes,
                replies=replies,
                contributors=contributors,
            )

            workflows.append(
                Workflow(
                    workflow=title or "Untitled",
                    platform="Forum",
                    popularity_metrics=metrics,
                    country=DEFAULT_COUNTRY,
                    url=topic_url,
                )
            )

    except Exception as exc:  # noqa: BLE001
        logger.error("Error fetching Discourse data: %s", exc)

    return workflows
