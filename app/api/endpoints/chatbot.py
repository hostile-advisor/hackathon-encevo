"""API endpoints for Lambda function integration"""

from fastapi import APIRouter, HTTPException, status
from app.services.lambda_service import lambda_service
from app.models.consumption_analysis_request import ConsumptionAnalysisRequest
from app.models.consumption_analysis_response import ConsumptionAnalysisResponse

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


@router.post("/ask", response_model=ConsumptionAnalysisResponse)
async def ask_chatbot(request: ConsumptionAnalysisRequest):
    """
    Ask the AI chatbot questions about consumption data
    
    This endpoint allows the frontend chatbot to ask questions about energy consumption
    patterns, P-Ref compliance, and get AI-powered insights.
    
    Example request:
    ```json
    {
      "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00002",
      "from": "2023-06-14T23:00:00",
      "to": "2023-06-15T01:00:00",
      "pRefKw": 10,
      "question": "Where are my consumption peaks on this day and am I above my P-Ref?"
    }
    ```
    """
    try:
        # Call the Lambda service
        result = await lambda_service.analyze_consumption(
            metering_point_code=request.metering_point_code,
            from_time=request.from_time,
            to_time=request.to_time,
            p_ref_kw=request.p_ref_kw,
            question=request.question
        )
        
        return {
            "metering_point_code": request.metering_point_code,
            "from_time": request.from_time,
            "to_time": request.to_time,
            "p_ref_kw": request.p_ref_kw,
            "question": request.question,
            "analysis_result": result
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot request failed: {str(e)}"
        )


@router.get("/health")
async def chatbot_health():
    """Check if the chatbot service is configured"""
    return {
        "status": "healthy",
        "service": "AI Chatbot",
        "lambda_url": lambda_service.lambda_url
    }
