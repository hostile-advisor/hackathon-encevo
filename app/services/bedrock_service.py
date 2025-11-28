"""Service for calling Amazon Bedrock"""

import boto3
import json
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from app.core.config import settings
from app.repositories.metering_data_repository import metering_data_repository


class BedrockService:
    """Service for interacting with Amazon Bedrock"""
    
    def __init__(self):
        self.region = settings.AWS_REGION
        self.aws_access_key_id = settings.AWS_ACCESS_KEY_ID
        self.aws_secret_access_key = settings.AWS_SECRET_ACCESS_KEY
        
        # Use the latest GPT-4o model via Bedrock
        self.model_id = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"  # Claude 3.5 Sonnet (latest available)
        
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=self.region,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key
        )
        
        # PeakPilot product context
        self.product_context = """
PeakPilot Product Information:
- PeakPilot is an energy management application that helps customers monitor and optimize their power consumption
- Customers have a reference power threshold (P-Ref), typically 3 kW in examples
- Customers pay penalties to grid operators when their consumption exceeds the reference power

Token System:
- Customers can collect tokens during busy grid hours to compensate for penalties
- Busy grid hours (token collection periods):
  * Morning: 6:00 AM to 9:00 AM
  * Evening: 6:00 PM to 10:00 PM
- Token Collection: Earn 1 token for each 15-minute interval where consumption stays UNDER the reference power during busy hours
- Token Spending:
  * Non-busy hours: 20 tokens compensate one 15-minute penalty interval
  * Busy hours: 40 tokens compensate one 15-minute penalty interval
- Tokens help customers reduce their overall grid operator penalties
"""
    
    async def _fetch_metering_data(self, metering_point_code: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        Fetch historical metering data for the specified number of days
        
        Args:
            metering_point_code: The metering point code
            days: Number of days to fetch (default: 30)
            
        Returns:
            List of metering data records
        """
        try:
            # Calculate date range starting from January 1, 2024
            start_date = datetime(2024, 1, 1)
            end_date = start_date + timedelta(days=days)
            
            # Format dates for Athena query
            start_time = start_date.strftime("%Y-%m-%d %H:%M:%S")
            end_time = end_date.strftime("%Y-%m-%d %H:%M:%S")
            
            print(f"[DEBUG] Fetching {days} days of data for {metering_point_code}")
            print(f"[DEBUG] Date range: {start_time} to {end_time}")
            
            # Query data using repository
            data = metering_data_repository.get_metering_data_by_date_range(
                metering_point_code=metering_point_code,
                start_date=start_date,
                end_date=end_date,
                limit=10000
            )
            
            print(f"[DEBUG] Fetched {len(data)} metering data records")
            return data
            
        except Exception as e:
            print(f"[ERROR] Failed to fetch metering data: {str(e)}")
            return []
    
    async def ask_question(
        self,
        question: str,
        metering_point_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: int = 2000,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Ask a question to Amazon Bedrock using Claude 3.5 Sonnet
        
        Args:
            question: The question to ask
            metering_point_code: Optional metering point code for context
            context: Optional context/parameters to include
            max_tokens: Maximum tokens in response
            temperature: Temperature for response generation (0.0-1.0)
            
        Returns:
            Response from Bedrock
        """
        try:
            # Build comprehensive prompt with PeakPilot context
            prompt_parts = [self.product_context]
            
            # Add metering point code if provided
            if metering_point_code:
                prompt_parts.append(f"\nMetering Point Code: {metering_point_code}")
                
                # Fetch last 30 days of metering data
                metering_data = await self._fetch_metering_data(metering_point_code, days=30)
                
                if metering_data:
                    # Summarize the data for better token efficiency
                    data_summary = {
                        "total_records": len(metering_data),
                        "date_range": {
                            "start": metering_data[0].get("ts") if metering_data else None,
                            "end": metering_data[-1].get("ts") if metering_data else None
                        },
                        "sample_recent_data": metering_data[-20:] if len(metering_data) > 20 else metering_data,  # Last 20 records
                        "statistics": self._calculate_statistics(metering_data)
                    }
                    prompt_parts.append(f"\nMetering Data (Last 30 Days):\n{json.dumps(data_summary, indent=2)}")
                else:
                    prompt_parts.append("\nNote: No metering data available for the last 30 days.")
            
            # Add additional context if provided
            if context:
                prompt_parts.append(f"\nAdditional Context: {json.dumps(context, indent=2)}")
            
            # Add the user's question
            prompt_parts.append(f"\nQuestion: {question}")
            
            prompt = "\n".join(prompt_parts)
            
            print(f"[DEBUG] Calling Bedrock with model: {self.model_id}")
            print(f"[DEBUG] Question: {question}")
            if metering_point_code:
                print(f"[DEBUG] Metering Point Code: {metering_point_code}")
            if context:
                print(f"[DEBUG] Context: {context}")
            
            # Prepare the request body for Claude 3.5
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            # Call Bedrock
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                contentType="application/json",
                accept="application/json",
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            print(f"[DEBUG] Bedrock response received")
            print(f"[DEBUG] Response: {response_body}")
            
            # Extract the text content from Claude's response
            answer = response_body['content'][0]['text']
            
            return {
                "question": question,
                "answer": answer,
                "model": self.model_id,
                "usage": response_body.get('usage', {}),
                "context_provided": context is not None
            }
            
        except Exception as e:
            print(f"[ERROR] Bedrock request failed: {str(e)}")
            raise Exception(f"Failed to call Bedrock: {str(e)}")
    
    def _calculate_statistics(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate statistics from metering data"""
        if not data:
            return {}
        
        try:
            loads = [float(record.get('load', 0)) for record in data if record.get('load')]
            tokens_gained = [float(record.get('token_gained', 0)) for record in data if record.get('token_gained')]
            
            return {
                "load": {
                    "min": min(loads) if loads else 0,
                    "max": max(loads) if loads else 0,
                    "avg": sum(loads) / len(loads) if loads else 0,
                    "total": sum(loads) if loads else 0
                },
                "tokens": {
                    "total_gained": sum(tokens_gained) if tokens_gained else 0,
                    "records_with_tokens": len([t for t in tokens_gained if t > 0])
                },
                "total_intervals": len(data)
            }
        except Exception as e:
            print(f"[ERROR] Failed to calculate statistics: {str(e)}")
            return {}


# Singleton instance
bedrock_service = BedrockService()
