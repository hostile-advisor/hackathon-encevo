from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class BedrockRequest(BaseModel):
    """Request schema for Bedrock questions"""
    
    question: str = Field(
        ..., 
        description="The question to ask Bedrock",
        example="What are the best practices for reducing energy consumption during peak hours?"
    )
    metering_point_code: Optional[str] = Field(
        None,
        description="Optional metering point code to provide context",
        example="LU_ENO_DELPHI_LU_virtual_ind_00048"
    )
    context: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional context or parameters to provide with the question",
        example={"time_period": "peak_hours", "location": "Luxembourg"}
    )
    max_tokens: int = Field(
        2000,
        description="Maximum tokens in the response",
        ge=100,
        le=4096
    )
    temperature: float = Field(
        0.7,
        description="Temperature for response generation (0.0-1.0)",
        ge=0.0,
        le=1.0
    )
