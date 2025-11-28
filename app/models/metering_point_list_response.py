from pydantic import BaseModel
from typing import List


class MeteringPointListResponse(BaseModel):
    """Response for metering points list"""
    metering_points: List[str]
    count: int
