"""Repository for metering data queries"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from app.db.athena import athena_service


class MeteringDataRepository:
    """Repository for querying metering data from Athena"""
    
    def __init__(self):
        self.athena_service = athena_service
    
    def get_metering_data(
        self,
        metering_point_code: str,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        limit: int = 10000
    ) -> List[Dict[str, Any]]:
        """
        Get metering data for a specific metering point code
        
        Args:
            metering_point_code: The metering point code
            start_time: Optional start time (YYYY-MM-DD HH:MM:SS)
            end_time: Optional end time (YYYY-MM-DD HH:MM:SS)
            limit: Maximum number of records to return
            
        Returns:
            List of metering data records
        """
        # Build WHERE clause
        where_conditions = [f"metering_point_code = '{metering_point_code}'"]
        
        if start_time:
            where_conditions.append(f"ts >= TIMESTAMP '{start_time}'")
        
        if end_time:
            where_conditions.append(f"ts <= TIMESTAMP '{end_time}'")
        
        where_clause = " AND ".join(where_conditions)
        
        # Query all columns from Athena table
        return self.athena_service.query_table(
            columns="*",
            where_clause=where_clause,
            order_by="ts ASC",
            limit=limit
        )
    
    def get_metering_data_by_date_range(
        self,
        metering_point_code: str,
        start_date: datetime,
        end_date: datetime,
        limit: int = 10000
    ) -> List[Dict[str, Any]]:
        """
        Get metering data for a specific date range
        
        Args:
            metering_point_code: The metering point code
            start_date: Start datetime
            end_date: End datetime
            limit: Maximum number of records to return
            
        Returns:
            List of metering data records
        """
        start_time = start_date.strftime("%Y-%m-%d %H:%M:%S")
        end_time = end_date.strftime("%Y-%m-%d %H:%M:%S")
        
        return self.get_metering_data(
            metering_point_code=metering_point_code,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )


# Singleton instance
metering_data_repository = MeteringDataRepository()
