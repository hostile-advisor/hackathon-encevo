"""API endpoints for Amazon Bedrock integration"""

from fastapi import APIRouter, HTTPException, status
from app.services.bedrock_service import bedrock_service
from app.models.bedrock_request import BedrockRequest
from app.models.bedrock_response import BedrockResponse

router = APIRouter(prefix="/bedrock", tags=["bedrock"])


@router.post("/ask", response_model=BedrockResponse)
async def ask_bedrock(request: BedrockRequest):
    """
    Ask a question to Amazon Bedrock AI
    
    Uses Claude 3.5 Sonnet (latest model) to answer questions with optional context.
    
    Example request:
    ```json
    {
      "question": "What are the best practices for reducing energy consumption during peak hours?",
      "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00048",
      "context": {
        "time_period": "peak_hours",
        "location": "Luxembourg"
      },
      "max_tokens": 2000,
      "temperature": 0.7
    }
    ```
    """
    try:
        result = await bedrock_service.ask_question(
            question=request.question,
            metering_point_code=request.metering_point_code,
            context=request.context,
            max_tokens=request.max_tokens,
            temperature=request.temperature
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Bedrock request failed: {str(e)}"
        )


@router.get("/health")
async def bedrock_health():
    """Check if Bedrock service is configured"""
    return {
        "status": "healthy",
        "service": "Amazon Bedrock",
        "model": bedrock_service.model_id,
        "region": bedrock_service.region
    }
