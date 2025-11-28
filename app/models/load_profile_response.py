from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class LoadProfileResponse(BaseModel):
    """Response for load profile queries"""
    metering_point_code: str
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    data: List[Dict[str, Any]]
    count: int
