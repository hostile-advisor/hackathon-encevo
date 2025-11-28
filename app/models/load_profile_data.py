from pydantic import BaseModel
from typing import Optional


class LoadProfileData(BaseModel):
    """Single load profile data point"""
    metering_point_code: str
    ts: str  # Timestamp as string
    load: float
    token_gained: Optional[float] = None
    token_price: Optional[float] = None
