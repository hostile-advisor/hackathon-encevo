from pydantic import BaseModel
from typing import Optional


class LoadStatsResponse(BaseModel):
    """Response for load statistics"""
    metering_point_code: str
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    count: int
    min_load: Optional[float] = None
    max_load: Optional[float] = None
    avg_load: Optional[float] = None
    total_load: Optional[float] = None
