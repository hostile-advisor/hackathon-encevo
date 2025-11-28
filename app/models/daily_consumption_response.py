from pydantic import BaseModel
from typing import List, Dict


class TokenCollectionWindows(BaseModel):
    """Token collection time windows"""
    morning: str = "6:00 AM - 9:00 AM"
    evening: str = "6:00 PM - 10:00 PM"


class DailyConsumptionMetadata(BaseModel):
    """Metadata for daily consumption data"""
    date: str
    unit: str = "kW"
    interval: str = "quarter-hour"
    totalIntervals: int
    tokenCollectionWindows: TokenCollectionWindows = TokenCollectionWindows()


class DailyConsumptionResponse(BaseModel):
    """Response for daily consumption data in frontend format"""
    dailyConsumption: List[float]
    tokensGained: List[int]
    tokensSpent: List[int]
    penalties: List[bool]
    threshold: float
    metadata: DailyConsumptionMetadata
