from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List
from datetime import datetime
from app.repositories.metering_data_repository import metering_data_repository
from app.models.load_profile_response import LoadProfileResponse
from app.models.daily_consumption_response import DailyConsumptionResponse, DailyConsumptionMetadata
from app.models.metering_point_list_response import MeteringPointListResponse
from app.models.load_stats_response import LoadStatsResponse
from app.core.config import settings

router = APIRouter(prefix="/metering-data", tags=["metering-data"])


@router.get("/", response_model=DailyConsumptionResponse)
async def get_load_profiles(
    metering_point_code: str = Query(..., description="Metering point code to filter by"),
    start_time: Optional[str] = Query(None, description="Start timestamp (YYYY-MM-DD HH:MM:SS)"),
    end_time: Optional[str] = Query(None, description="End timestamp (YYYY-MM-DD HH:MM:SS)"),
    limit: int = Query(10000, ge=1, le=10000, description="Maximum number of rows")
):
    """
    Get metering data in frontend-compatible format
    
    Example:
    - /metering-data/?metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00012
    - /metering-data/?metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00012&start_time=2022-01-01 00:00:00&end_time=2022-01-01 23:59:59
    """
    try:
        # Query data using repository
        data = metering_data_repository.get_metering_data(
            metering_point_code=metering_point_code,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No data found for the specified parameters"
            )
        
        # Extract values for arrays
        daily_consumption = []
        tokens_gained = []
        tokens_spent = []
        penalties = []
        
        for record in data:
            # Load values
            daily_consumption.append(float(record.get('load', 0)))
            
            # Token gained (convert to int)
            tokens_gained.append(int(record.get('token_gained', 0)))
            
            # Token spent (negative value or 0)
            spent = int(record.get('token_spent', 0))
            tokens_spent.append(-spent if spent > 0 else 0)
            
            # Penalties - true if covering_exceedance is true
            covering = str(record.get('covering_exceedance', 'False')).lower() == 'true'
            penalties.append(covering)
        
        # Get threshold (P-Ref) from first element
        threshold = float(3.0)
        
        # Extract date from first timestamp
        first_ts = data[0].get('ts', '')
        date_str = first_ts.split(' ')[0] if first_ts else datetime.now().strftime('%Y-%m-%d')
        
        # Build metadata
        metadata = DailyConsumptionMetadata(
            date=date_str,
            totalIntervals=len(data)
        )
        
        return DailyConsumptionResponse(
            dailyConsumption=daily_consumption,
            tokensGained=tokens_gained,
            tokensSpent=tokens_spent,
            penalties=penalties,
            threshold=threshold,
            metadata=metadata
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to query metering data: {str(e)}"
        )
