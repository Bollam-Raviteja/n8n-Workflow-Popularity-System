from pydantic import BaseModel
from typing import Optional, List

class PopularityMetrics(BaseModel):
    views: Optional[int] = 0
    likes: Optional[int] = 0
    comments: Optional[int] = 0
    replies: Optional[int] = 0
    contributors: Optional[int] = 0
    search_volume: Optional[int] = 0
    trend_percentage: Optional[float] = 0.0
    like_to_view_ratio: Optional[float] = 0.0
    comment_to_view_ratio: Optional[float] = 0.0

class Workflow(BaseModel):
    workflow: str
    platform: str
    popularity_metrics: PopularityMetrics
    country: str
    url: Optional[str] = None
    description: Optional[str] = None

class WorkflowList(BaseModel):
    workflows: List[Workflow]
    count: int
