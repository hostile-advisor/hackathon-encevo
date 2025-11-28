from pydantic import BaseModel
from typing import Any, Optional


class ConsumptionAnalysisResponse(BaseModel):
    """Response schema for consumption analysis"""
    
    metering_point_code: Optional[str] = None
    from_time: Optional[str] = None
    to_time: Optional[str] = None
    p_ref_kw: Optional[float] = None
    question: str
    analysis_result: Optional[Any] = None  # The actual response from Lambda can vary
    
    class Config:
        populate_by_name = True
