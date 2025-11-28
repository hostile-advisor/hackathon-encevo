from pydantic import BaseModel, Field
from typing import Optional


class ConsumptionAnalysisRequest(BaseModel):
    """Request schema for consumption analysis"""
    
    metering_point_code: Optional[str] = Field(
        None, 
        description="The metering point code to analyze",
        example="LU_ENO_DELPHI_LU_virtual_ind_00002"
    )
    from_time: Optional[str] = Field(
        None, 
        alias="from",
        description="Start time in ISO format",
        example="2023-06-14T23:00:00"
    )
    to_time: Optional[str] = Field(
        None, 
        alias="to",
        description="End time in ISO format",
        example="2023-06-15T01:00:00"
    )
    p_ref_kw: Optional[float] = Field(
        None, 
        description="Reference power in kW",
        example=10.0,
        gt=0
    )
    question: str = Field(
        ..., 
        description="Question to ask about the consumption data",
        example="Where are my consumption peaks on this day and am I above my P-Ref?"
    )
    
    class Config:
        populate_by_name = True
