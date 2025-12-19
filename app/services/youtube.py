import logging
from typing import Iterable, List

from youtubesearchpython import VideosSearch

from app.config import DEFAULT_COUNTRY
from app.models import PopularityMetrics, Workflow

logger = logging.getLogger(__name__)

SEARCH_QUERIES: tuple[str, ...] = (
    "n8n workflow",
    "n8n automation",
    "n8n tutorial",
    "n8n integration",
)


def _parse_count(value: object) -> int:
    if value is None:
        return 0
    if isinstance(value, int):
        return value
    text = str(value)
    digits = "".join(ch for ch in text if ch.isdigit())
    return int(digits) if digits else 0


def _extract_description(snippet: object) -> str:
    if isinstance(snippet, list) and snippet:
        return " ".join(part.get("text", "") for part in snippet if isinstance(part, dict)).strip()
    if isinstance(snippet, str):
        return snippet.strip()
    return ""


def fetch_youtube_workflows(limit: int = 20) -> List[Workflow]:
    limit = max(1, limit)
    workflows: list[Workflow] = []
    seen_ids: set[str] = set()

    for query in SEARCH_QUERIES:
        if len(workflows) >= limit:
            break

        try:
            search = VideosSearch(query, limit=min(20, limit - len(workflows)))
            results: Iterable[dict] = search.result().get("result", [])
        except Exception as exc:  # noqa: BLE001
            logger.warning("YouTube search failed for '%s': %s", query, exc)
            results = []

        for video in results:
            if len(workflows) >= limit:
                break

            video_id = video.get("id")
            if not video_id or video_id in seen_ids:
                continue
            seen_ids.add(video_id)

            title = (video.get("title") or "Unknown").strip()
            view_text = video.get("viewCount", {}).get("short")
            views = _parse_count(view_text)
            description = _extract_description(video.get("descriptionSnippet"))

            metrics = PopularityMetrics(
                views=views,
                likes=0,
                comments=0,
                like_to_view_ratio=0.0,
                comment_to_view_ratio=0.0,
            )

            workflows.append(
                Workflow(
                    workflow=title,
                    platform="YouTube",
                    popularity_metrics=metrics,
                    country=DEFAULT_COUNTRY,
                    url=video.get("link") or f"https://www.youtube.com/watch?v={video_id}",
                    description=description,
                )
            )

    if not workflows:
        logger.info("YouTube search returned no results; using fallback data")
        fallback = [
            ("Build automations with n8n", "https://www.youtube.com/watch?v=dummy1"),
            ("Top 5 n8n workflow ideas", "https://www.youtube.com/watch?v=dummy2"),
            ("n8n integrations quickstart", "https://www.youtube.com/watch?v=dummy3"),
        ]
        for title, url in fallback[:limit]:
            workflows.append(
                Workflow(
                    workflow=title,
                    platform="YouTube",
                    popularity_metrics=PopularityMetrics(views=0),
                    country=DEFAULT_COUNTRY,
                    url=url,
                    description="",
                )
            )

    return workflows
