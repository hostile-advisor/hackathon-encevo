"""Service for calling external Lambda function"""

import httpx
from typing import Optional
from app.core.config import settings


class LambdaService:
    """Service for interacting with the AI Lambda function"""
    
    def __init__(self):
        self.lambda_url = "https://hq5lp4x4aizew2dibhahbzitay0alcfi.lambda-url.us-west-2.on.aws/"
        self.timeout = 30.0  # seconds
    
    async def analyze_consumption(
        self,
        metering_point_code: str,
        from_time: str,
        to_time: str,
        p_ref_kw: float,
        question: str
    ) -> dict:
        """
        Call the Lambda function to analyze consumption data
        
        Args:
            metering_point_code: The metering point code (mapped to podId)
            from_time: Start time in ISO format (e.g., "2023-06-14T23:00:00")
            to_time: End time in ISO format (e.g., "2023-06-15T01:00:00")
            p_ref_kw: Reference power in kW
            question: The question to ask about the consumption
            
        Returns:
            Response from the Lambda function
        """
        payload = {
            "podId": metering_point_code,
            "from": from_time,
            "to": to_time,
            "pRefKw": p_ref_kw,
            "question": question
        }
        
        print(f"[DEBUG] Calling Lambda with payload: {payload}")
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    self.lambda_url,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                
                print(f"[DEBUG] Lambda response status: {response.status_code}")
                response.raise_for_status()
                
                result = response.json()
                print(f"[DEBUG] Lambda response: {result}")
                
                return result
                
            except httpx.TimeoutException:
                print(f"[ERROR] Lambda request timed out after {self.timeout}s")
                raise Exception(f"Lambda function timed out after {self.timeout} seconds")
            except httpx.HTTPStatusError as e:
                print(f"[ERROR] Lambda returned error status: {e.response.status_code}")
                print(f"[ERROR] Response body: {e.response.text}")
                raise Exception(f"Lambda function returned error: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                print(f"[ERROR] Lambda request failed: {str(e)}")
                raise Exception(f"Failed to call Lambda function: {str(e)}")


# Singleton instance
lambda_service = LambdaService()
