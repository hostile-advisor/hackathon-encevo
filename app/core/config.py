from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # Project info
    PROJECT_NAME: str = "FastAPI Application"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "A FastAPI application with best practices"
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # CORS settings
    ALLOWED_ORIGINS: List[str] = ["*"]

    # AWS Athena settings
    AWS_REGION: str = "us-west-2"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    ATHENA_DATABASE: str = "peak_pilot"
    ATHENA_TABLE: str = "v_metering_data_demo"
    ATHENA_CATALOG: str = "awsdatacatalog"
    ATHENA_OUTPUT_LOCATION: str = "s3://query-results-wth"
    ATHENA_WORKGROUP: str = "athenaSQL"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
