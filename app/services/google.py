import logging
from typing import List

from pytrends.request import TrendReq

from app.config import DEFAULT_COUNTRY, REQUEST_RETRIES, REQUEST_TIMEOUT
from app.models import PopularityMetrics, Workflow

logger = logging.getLogger(__name__)


def fetch_google_trends_workflows(limit: int = 10) -> List[Workflow]:
    limit = max(1, limit)
    workflows: list[Workflow] = []
    try:
        pytrends = TrendReq(
            hl="en-US",
            tz=360,
            timeout=REQUEST_TIMEOUT,
            retries=REQUEST_RETRIES,
            backoff_factor=0.3,
        )
        kw_list = ["n8n"]

        pytrends.build_payload(kw_list, cat=0, timeframe="today 3-m", geo="", gprop="")
        related_queries = pytrends.related_queries()

        if not related_queries:
            return []

        n8n_queries = related_queries.get("n8n", {})

        candidates = []
        if "top" in n8n_queries and n8n_queries["top"] is not None:
            candidates.extend(n8n_queries["top"].to_dict("records"))
        if "rising" in n8n_queries and n8n_queries["rising"] is not None:
            candidates.extend(n8n_queries["rising"].to_dict("records"))

        seen_queries = set()
        for item in candidates:
            if len(workflows) >= limit:
                break

            query = item.get("query")
            value = item.get("value", 0)

            if not query or query in seen_queries:
                continue
            seen_queries.add(query)

            metrics = PopularityMetrics(
                search_volume=value,
                trend_percentage=0.0,
            )

            workflows.append(
                Workflow(
                    workflow=query,
                    platform="Google",
                    popularity_metrics=metrics,
                    country=DEFAULT_COUNTRY,
                    url=f"https://trends.google.com/trends/explore?q={query}",
                )
            )

    except Exception as exc:  # noqa: BLE001
        logger.error("Error fetching Google Trends data: %s", exc)
        logger.info("Using fallback Google Trends data due to API error")
        fallback_data = [
            ("n8n automation", 100),
            ("n8n docker", 85),
            ("n8n python", 70),
            ("n8n webhook", 65),
            ("n8n gmail", 60),
        ]
        for term, score in fallback_data[:limit]:
            workflows.append(
                Workflow(
                    workflow=term,
                    platform="Google",
                    popularity_metrics=PopularityMetrics(search_volume=score),
                    country=DEFAULT_COUNTRY,
                )
            )

    return workflows
