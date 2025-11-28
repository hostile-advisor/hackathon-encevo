from pydantic import BaseModel
from typing import Optional, Dict, Any


class BedrockResponse(BaseModel):
    """Response schema for Bedrock answers"""
    
    question: str
    answer: str
    model: str
    usage: Optional[Dict[str, Any]] = None
    context_provided: bool
