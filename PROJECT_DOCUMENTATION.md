# PeakPilot Backend API - Complete Project Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Data Model](#data-model)
6. [API Endpoints](#api-endpoints)
7. [Services & Integration](#services--integration)
8. [Repository Layer](#repository-layer)
9. [Deployment](#deployment)
10. [Configuration](#configuration)
11. [Development Workflow](#development-workflow)

---

## Project Overview

**PeakPilot** is an energy management application that helps customers monitor and optimize their power consumption by tracking usage against a reference power threshold (P-Ref) and implementing a token-based penalty compensation system.

### Business Problem
- Customers pay penalties to grid operators when their consumption exceeds their reference power (P-Ref)
- Grid operators offer a token system that allows customers to compensate for penalties
- Tokens are collected during busy grid hours when consumption stays below P-Ref
- Tokens can be spent to offset penalty charges during periods of excess consumption

### Solution
A FastAPI-based backend that:
1. Queries metering data from AWS Athena
2. Calculates token gains/losses and penalty coverage in real-time
3. Provides AI-powered consumption analysis via Amazon Bedrock (Claude 3.5 Sonnet)
4. Integrates with external Lambda functions for advanced analytics
5. Serves data in frontend-compatible formats for visualization

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend Application                      │
│                    (React/Next.js - separate)                   │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/REST
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend (This Project)              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   API Layer  │  │   Services   │  │ Repositories │         │
│  │  (Endpoints) │─▶│   (Business  │─▶│   (Data      │         │
│  │              │  │    Logic)    │  │    Access)   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└───────┬──────────────────┬──────────────────┬──────────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ AWS Lambda   │  │   Amazon     │  │  AWS Athena  │
│  Function    │  │   Bedrock    │  │  (Database)  │
│ (AI Chat)    │  │ (Claude 3.5) │  │              │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Layered Architecture

**1. API Layer** (`app/api/endpoints/`)
- REST endpoint definitions
- Request/response validation
- HTTP status code handling
- Error handling

**2. Service Layer** (`app/services/`)
- Business logic implementation
- External service integration (Bedrock, Lambda)
- Data transformation
- Token calculation logic

**3. Repository Layer** (`app/repositories/`)
- Data access abstraction
- Athena query construction
- WHERE clause building
- Result mapping

**4. Model Layer** (`app/models/`)
- Pydantic schemas for request/response validation
- Type safety
- API documentation

**5. Core Layer** (`app/core/`)
- Configuration management
- Settings validation

**6. Database Layer** (`app/db/`)
- AWS Athena client implementation
- Query execution with polling
- Connection management

---

## Technology Stack

### Backend Framework
- **FastAPI 0.104.1** - Modern, high-performance web framework
  - Automatic OpenAPI/Swagger documentation
  - Built-in data validation with Pydantic
  - Async/await support
  - Type hints and IDE support

### Data Processing
- **Pandas 2.1.4** - Data manipulation and analysis
- **NumPy** - Numerical computations

### AWS Services
- **AWS Athena** - Serverless SQL query engine
  - Database: `peak_pilot`
  - Table: `v_metering_data_demo`
  - Query engine for S3-based data lake
  
- **Amazon Bedrock** - AI/ML service
  - Model: `us.anthropic.claude-3-5-sonnet-20241022-v2:0`
  - Purpose: Natural language Q&A about consumption data
  
- **AWS Lambda** - Serverless compute (external service)
  - URL: `https://hq5lp4x4aizew2dibhahbzitay0alcfi.lambda-url.us-west-2.on.aws/`
  - Purpose: Advanced consumption analysis

### AWS SDK & Clients
- **boto3 1.34.34** - AWS SDK for Python
  - Bedrock Runtime client
  - Athena client with query execution and polling
  
- **httpx 0.25.2** - Async HTTP client for Lambda calls

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **Amazon ECR** - Container registry
- **Amazon ECS Fargate** - Container orchestration
- **AWS CloudWatch** - Logging and monitoring

### Development Tools
- **Uvicorn 0.24.0** - ASGI server
- **Python 3.9+** - Programming language

---

## Project Structure

```
hackathon-encevo/
│
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── metering_data.py      # Metering data endpoints
│   │   │   ├── chatbot.py            # Lambda chatbot integration
│   │   │   └── bedrock.py            # Bedrock AI endpoints
│   │   └── router.py                 # Main API router
│   │
│   ├── core/
│   │   └── config.py                 # Configuration & settings
│   │
│   ├── db/
│   │   └── athena.py                 # Athena service implementation
│   │
│   ├── models/
│   │   ├── load_profile_data.py      # Load profile schema
│   │   ├── load_profile_response.py  # Load profile response
│   │   ├── daily_consumption_response.py  # Daily consumption format
│   │   ├── consumption_analysis_request.py  # Chatbot request
│   │   ├── consumption_analysis_response.py # Chatbot response
│   │   ├── bedrock_request.py        # Bedrock request schema
│   │   └── bedrock_response.py       # Bedrock response schema
│   │
│   ├── repositories/
│   │   └── metering_data_repository.py  # Data access layer
│   │
│   └── services/
│       ├── bedrock_service.py        # Amazon Bedrock integration
│       └── lambda_service.py         # Lambda function integration
│
├── scripts/
│   ├── demo_data.csv                 # Sample metering data
│   ├── process_demo_data.py          # Data preprocessing script
│   ├── add_token_tracking.py        # Token calculation script
│   ├── demo_data_processed.csv       # Processed data with calculations
│   └── demo_data_with_tokens.csv     # Final data with token tracking
│
├── main.py                           # Application entry point
├── requirements.txt                  # Python dependencies
├── Dockerfile                        # Container definition
├── docker-compose.yml                # Local development setup
├── ecs-task-definition.json          # ECS deployment config
├── push-to-ecr.sh                    # ECR deployment script
├── deploy-to-ecs.sh                  # ECS deployment script
└── ECS_DEPLOYMENT.md                 # Deployment documentation
```

---

## Data Model

### Athena Table Schema

**Table:** `peak_pilot.v_metering_data_demo`

| Column | Type | Description |
|--------|------|-------------|
| `metering_point_code` | VARCHAR | Unique identifier for metering point |
| `ts` | TIMESTAMP(3) | Timestamp of measurement (15-min intervals) |
| `load` | DOUBLE | Power consumption in kW |
| `token_gained` | INTEGER | Tokens earned (1 or 0) |
| `token_price` | INTEGER | Cost to compensate penalty (20 or 40) |
| `reference_power` | DOUBLE | P-Ref threshold (typically 3.0 kW) |
| `exceeding_pref` | BOOLEAN | True if load > reference_power |
| `cumulative_tokens` | INTEGER | Running token balance |
| `token_spent` | INTEGER | Tokens spent to cover penalty |
| `covering_exceedance` | BOOLEAN | True if tokens covered exceedance |

### Token System Rules

#### Token Collection (Busy Hours)
- **Morning Window:** 6:00 AM - 9:00 AM
- **Evening Window:** 6:00 PM - 10:00 PM
- **Earning Criteria:** Load < P-Ref during busy hours
- **Token Gain:** 1 token per 15-minute interval

#### Token Spending
- **Non-Busy Hours:** 20 tokens compensate one 15-minute penalty
- **Busy Hours:** 40 tokens compensate one 15-minute penalty
- **Spending Criteria:** 
  - Cumulative tokens ≥ token price
  - Load > P-Ref (penalty is occurring)
  
#### Token Calculation Logic

```python
# For each 15-minute interval:
is_busy = (6 <= hour < 9) or (18 <= hour < 22)
token_price = 40 if is_busy else 20

# Token gaining
if load < P_REF and is_busy:
    token_gained = 1
    cumulative_tokens += 1
else:
    token_gained = 0

# Token spending
if load > P_REF:
    if cumulative_tokens >= token_price:
        token_spent = token_price
        cumulative_tokens -= token_price
        covering_exceedance = True  # Penalty compensated
    else:
        token_spent = 0
        covering_exceedance = False  # Uncompensated penalty
else:
    token_price = 0  # No penalty, no price shown
```

---

## API Endpoints

### Base URL
- **Local:** `http://localhost:8000`
- **Production:** `https://your-ecs-service-url.amazonaws.com`

### Interactive Documentation
- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`

---

### 1. Metering Data Endpoints

#### `GET /api/metering-data/`

Get metering data with calculated token tracking in frontend-compatible format.

**Query Parameters:**
- `metering_point_code` (required): Metering point identifier
- `start_time` (optional): Start timestamp (YYYY-MM-DD HH:MM:SS)
- `end_time` (optional): End timestamp (YYYY-MM-DD HH:MM:SS)
- `limit` (optional): Max records (default: 10000)

**Response Model:** `DailyConsumptionResponse`

```json
{
  "dailyConsumption": [1.6072, 1.4296, 1.8336, ...],
  "tokensGained": [0, 0, 0, 1, 1, ...],
  "tokensSpent": [0, 0, -20, 0, -40, ...],
  "penalties": [false, false, true, false, ...],
  "threshold": 3.0,
  "metadata": {
    "date": "2022-01-01",
    "unit": "kW",
    "interval": "quarter-hour",
    "totalIntervals": 96,
    "tokenCollectionWindows": {
      "morning": "6:00 AM - 9:00 AM",
      "evening": "6:00 PM - 10:00 PM"
    }
  }
}
```

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/metering-data/?metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00012&start_time=2022-01-01%2000:00:00&end_time=2022-01-01%2023:59:59"
```

**Business Logic:**
1. Query Athena for raw metering data
2. Extract load values into `dailyConsumption` array
3. Extract token gains into `tokensGained` array
4. Convert token spending to negative values
5. Map `covering_exceedance` to `penalties` array
6. Set threshold from reference power
7. Extract date and interval count for metadata

---

### 2. Chatbot Endpoints (Lambda Integration)

#### `POST /api/chatbot/ask`

Ask questions about consumption data via external Lambda function.

**Request Body:** `ConsumptionAnalysisRequest`

```json
{
  "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00002",
  "from": "2023-06-14T23:00:00",
  "to": "2023-06-15T01:00:00",
  "pRefKw": 10.0,
  "question": "Where are my consumption peaks and am I above P-Ref?"
}
```

**All parameters except `question` are optional.**

**Response Model:** `ConsumptionAnalysisResponse`

```json
{
  "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00002",
  "from_time": "2023-06-14T23:00:00",
  "to_time": "2023-06-15T01:00:00",
  "p_ref_kw": 10.0,
  "question": "Where are my consumption peaks...",
  "analysis_result": {
    "answer": "Based on the data...",
    "insights": [...],
    "recommendations": [...]
  }
}
```

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/chatbot/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How can I optimize my consumption?"
  }'
```

**Integration Flow:**
1. FastAPI receives request
2. Maps `metering_point_code` to `podId`
3. Calls Lambda function URL via httpx
4. Returns Lambda response to frontend

---

#### `GET /api/chatbot/health`

Check chatbot service health.

**Response:**
```json
{
  "status": "healthy",
  "service": "AI Chatbot",
  "lambda_url": "https://hq5lp4x4aizew2dibhahbzitay0alcfi.lambda-url.us-west-2.on.aws/"
}
```

---

### 3. Bedrock AI Endpoints

#### `POST /api/bedrock/ask`

Ask questions to Amazon Bedrock AI (Claude 3.5 Sonnet) with comprehensive PeakPilot context.

**Request Body:** `BedrockRequest`

```json
{
  "question": "What strategies can I use to reduce penalties?",
  "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00048",
  "context": {
    "time_period": "peak_hours",
    "location": "Luxembourg"
  },
  "max_tokens": 2000,
  "temperature": 0.7
}
```

**Response Model:** `BedrockResponse`

```json
{
  "question": "What strategies...",
  "answer": "Based on your 30-day consumption data and the PeakPilot token system...",
  "model": "us.anthropic.claude-3-5-sonnet-20241022-v2:0",
  "usage": {
    "input_tokens": 1523,
    "output_tokens": 487
  },
  "context_provided": true
}
```

**Context Automatically Provided to Claude:**

1. **PeakPilot Product Information**
   - Reference power concept
   - Penalty system explanation
   
2. **Token System Rules**
   - Busy hour windows
   - Token collection criteria
   - Token spending rules
   - Penalty compensation logic

3. **Metering Data (Last 30 Days)**
   - Date range: Starting from 2024-01-01
   - Total records count
   - Recent sample data (last 20 records)
   - Statistics:
     - Load min/max/average
     - Total tokens gained
     - Number of intervals with tokens

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/bedrock/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What patterns do you see in my consumption?",
    "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00048"
  }'
```

**AI Integration Flow:**
1. Receive question and optional metering point code
2. Fetch 30 days of historical data from Athena
3. Calculate consumption statistics
4. Build comprehensive prompt with:
   - PeakPilot context
   - Token system rules
   - Metering data summary
   - User's question
5. Call Bedrock with Claude 3.5 Sonnet
6. Return AI-generated insights

---

#### `GET /api/bedrock/health`

Check Bedrock service configuration.

**Response:**
```json
{
  "status": "healthy",
  "service": "Amazon Bedrock",
  "model": "us.anthropic.claude-3-5-sonnet-20241022-v2:0",
  "region": "us-west-2"
}
```

---

## Services & Integration

### 1. Bedrock Service (`app/services/bedrock_service.py`)

**Purpose:** Integrate with Amazon Bedrock for AI-powered consumption analysis.

**Key Features:**
- Claude 3.5 Sonnet model integration
- Automatic PeakPilot context injection
- 30-day historical data fetching
- Token-efficient data summarization
- Statistical analysis

**Methods:**

```python
async def ask_question(
    question: str,
    metering_point_code: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None,
    max_tokens: int = 2000,
    temperature: float = 0.7
) -> Dict[str, Any]
```

**Configuration:**
- Model: `us.anthropic.claude-3-5-sonnet-20241022-v2:0`
- Region: `us-west-2`
- Credentials: AWS Access Key (configurable)

---

### 2. Lambda Service (`app/services/lambda_service.py`)

**Purpose:** Call external Lambda function for consumption analysis.

**Key Features:**
- Async HTTP client with httpx
- Timeout handling (30 seconds)
- Error handling and retries
- Request/response logging

**Methods:**

```python
async def analyze_consumption(
    metering_point_code: str,
    from_time: str,
    to_time: str,
    p_ref_kw: float,
    question: str
) -> dict
```

**Lambda Function URL:**
```
https://hq5lp4x4aizew2dibhahbzitay0alcfi.lambda-url.us-west-2.on.aws/
```

**Request Format:**
```json
{
  "podId": "LU_ENO_DELPHI_LU_virtual_ind_00002",
  "from": "2023-06-14T23:00:00",
  "to": "2023-06-15T01:00:00",
  "pRefKw": 10.0,
  "question": "Where are my peaks?"
}
```

---

## Repository Layer

### Metering Data Repository (`app/repositories/metering_data_repository.py`)

**Purpose:** Abstract Athena data access with clean query interface.

**Key Features:**
- WHERE clause construction
- TIMESTAMP casting for date comparisons
- Centralized column selection
- Result mapping to dictionaries

**Methods:**

#### 1. `get_metering_data()`
Query by metering point code with optional time filters.

```python
def get_metering_data(
    metering_point_code: str,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    limit: int = 10000
) -> List[Dict[str, Any]]
```

**Example:**
```python
data = metering_data_repository.get_metering_data(
    metering_point_code="LU_ENO_DELPHI_LU_virtual_ind_00012",
    start_time="2022-01-01 00:00:00",
    end_time="2022-01-01 23:59:59",
    limit=1000
)
```

**Generated SQL:**
```sql
SELECT *
FROM v_metering_data_demo
WHERE metering_point_code = 'LU_ENO_DELPHI_LU_virtual_ind_00012'
  AND ts >= TIMESTAMP '2022-01-01 00:00:00'
  AND ts <= TIMESTAMP '2022-01-01 23:59:59'
ORDER BY ts ASC
LIMIT 1000
```

#### 2. `get_metering_data_by_date_range()`
Query with datetime objects instead of strings.

```python
def get_metering_data_by_date_range(
    metering_point_code: str,
    start_date: datetime,
    end_date: datetime,
    limit: int = 10000
) -> List[Dict[str, Any]]
```

**Example:**
```python
from datetime import datetime

data = metering_data_repository.get_metering_data_by_date_range(
    metering_point_code="LU_ENO_DELPHI_LU_virtual_ind_00012",
    start_date=datetime(2022, 1, 1),
    end_date=datetime(2022, 1, 31),
    limit=5000
)
```

---

## Deployment

### Local Development

#### Prerequisites
- Docker & Docker Compose
- Python 3.9+
- AWS credentials

#### Start Application

```bash
# Clone repository
git clone <repository-url>
cd hackathon-encevo

# Start with Docker Compose
docker-compose up --build

# Application available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

---

### AWS ECS Deployment

#### Architecture
- **Container Registry:** Amazon ECR
- **Orchestration:** Amazon ECS Fargate
- **Networking:** VPC with public subnets
- **Logging:** CloudWatch Logs

#### Deployment Steps

**1. Push Image to ECR**

```bash
./push-to-ecr.sh
```

This script:
- Authenticates with ECR
- Builds Docker image for linux/amd64
- Tags image as `latest`
- Pushes to ECR repository

**ECR Repository:**
```
859558924061.dkr.ecr.us-west-2.amazonaws.com/backend-hackathon
```

**2. Deploy to ECS**

```bash
./deploy-to-ecs.sh
```

This script:
- Registers task definition
- Creates/updates ECS cluster
- Creates/updates ECS service
- Configures networking

**ECS Configuration:**
- **Cluster:** `fastapi-cluster`
- **Service:** `fastapi-athena-service`
- **Task Definition:** `fastapi-athena-task`
- **Launch Type:** Fargate
- **CPU:** 256 units
- **Memory:** 512 MB

**3. Access Application**

Find the public IP:
```bash
aws ecs list-tasks --cluster fastapi-cluster --region us-west-2
aws ecs describe-tasks --cluster fastapi-cluster --tasks <task-arn> --region us-west-2
```

Access at: `http://<public-ip>:8000`

---

### Environment Variables

#### Required Variables

```bash
# AWS Configuration
AWS_REGION=us-west-2
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>

# Athena Configuration
ATHENA_DATABASE=peak_pilot
ATHENA_TABLE=v_metering_data_demo
ATHENA_CATALOG=awsdatacatalog
ATHENA_OUTPUT_LOCATION=s3://query-results-wth
ATHENA_WORKGROUP=athenaSQL

# CORS Configuration
ALLOWED_ORIGINS=["*"]

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=false
```

#### Configuration Files

- **Local:** `docker-compose.yml`
- **Production:** `ecs-task-definition.json`
- **Example:** `.env.example`

---

## Configuration

### Settings Management (`app/core/config.py`)

Uses Pydantic Settings for type-safe configuration.

```python
class Settings(BaseSettings):
    # AWS Athena settings
    AWS_REGION: str = "us-west-2"
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    ATHENA_DATABASE: str = "peak_pilot"
    ATHENA_TABLE: str = "v_metering_data_demo"
    ATHENA_CATALOG: str = "awsdatacatalog"
    ATHENA_OUTPUT_LOCATION: str
    ATHENA_WORKGROUP: str = "athenaSQL"
    
    # CORS settings
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
```

**Features:**
- Environment variable loading
- Type validation
- Default values
- `.env` file support

---

## Development Workflow

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Run with Docker
docker-compose up --build
```

### Testing Endpoints

**1. Using Swagger UI**
- Navigate to `http://localhost:8000/docs`
- Interactive API testing interface
- Auto-generated from code

**2. Using cURL**

```bash
# Get metering data
curl -X GET "http://localhost:8000/api/metering-data/?metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00012"

# Ask chatbot
curl -X POST "http://localhost:8000/api/chatbot/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain my consumption"}'

# Ask Bedrock AI
curl -X POST "http://localhost:8000/api/bedrock/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How can I reduce penalties?",
    "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00048"
  }'
```

**3. Using httpie**

```bash
http GET localhost:8000/api/metering-data/ metering_point_code==LU_ENO_DELPHI_LU_virtual_ind_00012

http POST localhost:8000/api/chatbot/ask question="Analyze my consumption"

http POST localhost:8000/api/bedrock/ask \
  question="Give me optimization tips" \
  metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00048
```

### Data Processing Scripts

Located in `scripts/` directory for processing raw metering data.

**1. Process Demo Data**

```bash
cd scripts
python3 process_demo_data.py
```

**Input:** `demo_data.csv` (raw load data)

**Output:** `demo_data_processed.csv` with:
- `reference_power`: 3.0 kW
- `exceeding_pref`: Boolean (load > 3)
- `token_gained`: 1 if load < 3 during busy hours
- `token_price`: 40 (busy) or 20 (non-busy)

**2. Add Token Tracking**

```bash
cd scripts
python3 add_token_tracking.py
```

**Input:** `demo_data_processed.csv`

**Output:** `demo_data_with_tokens.csv` with:
- `cumulative_tokens`: Running balance
- `token_spent`: Tokens used to cover penalties
- `covering_exceedance`: Boolean (penalty compensated)

---

## Database Schema & Queries

### Athena Service (`app/db/athena.py`)

**Query Execution Flow:**

1. **Submit Query**
   ```python
   response = athena_client.start_query_execution(
       QueryString=query,
       QueryExecutionContext={'Database': database, 'Catalog': catalog},
       ResultConfiguration={'OutputLocation': output_location},
       WorkGroup=workgroup
   )
   ```

2. **Poll for Completion**
   ```python
   while status in ['QUEUED', 'RUNNING']:
       response = athena_client.get_query_execution(
           QueryExecutionId=query_execution_id
       )
       status = response['QueryExecution']['Status']['State']
   ```

3. **Fetch Results**
   ```python
   result_paginator = athena_client.get_paginator('get_query_results')
   result_iterator = result_paginator.paginate(
       QueryExecutionId=query_execution_id
   )
   ```

4. **Convert to DataFrame**
   ```python
   df = pd.DataFrame(results, columns=columns)
   return df.to_dict('records')
   ```

**Key Features:**
- Synchronous query execution with status polling
- Paginated result fetching
- Automatic DataFrame conversion
- Comprehensive error logging
- TIMESTAMP casting for date comparisons

---

## Error Handling

### HTTP Exception Handling

All endpoints use FastAPI's `HTTPException` for consistent error responses:

```python
try:
    # Business logic
    result = await service.do_something()
    return result
except HTTPException:
    raise  # Re-raise HTTP exceptions
except Exception as e:
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Operation failed: {str(e)}"
    )
```

### Common Error Responses

**400 Bad Request**
```json
{
  "detail": "Invalid metering point code format"
}
```

**404 Not Found**
```json
{
  "detail": "No data found for the specified parameters"
}
```

**500 Internal Server Error**
```json
{
  "detail": "Failed to query metering data: Connection timeout"
}
```

---

## Performance Considerations

### Query Optimization
- Default limit: 10,000 records
- Indexed columns: `metering_point_code`, `ts`
- TIMESTAMP casting for efficient date filtering
- Result pagination in Athena

### Caching Strategy
- Repository layer abstracts data access
- Future: Add Redis caching layer
- Future: Cache frequently accessed metering points

### Async Operations
- FastAPI async endpoints for concurrent requests
- httpx async client for Lambda calls
- boto3 async support for Bedrock

---

## Security

### Current Implementation
- AWS credentials in environment variables
- CORS enabled for all origins (`["*"]`)
- No authentication/authorization

### Production Recommendations

**1. Use IAM Roles**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "athena:*",
        "bedrock:InvokeModel",
        "s3:GetObject"
      ],
      "Resource": "*"
    }
  ]
}
```

**2. Implement Authentication**
- Add JWT token validation
- Use API Gateway with Cognito
- Implement rate limiting

**3. Restrict CORS**
```python
ALLOWED_ORIGINS: List[str] = [
    "https://your-frontend-domain.com",
    "https://app.peakpilot.com"
]
```

**4. Use Secrets Manager**
```bash
aws secretsmanager create-secret \
  --name peakpilot/aws-credentials \
  --secret-string '{"key":"value"}'
```

---

## Monitoring & Logging

### CloudWatch Logs
- Log Group: `/ecs/fastapi-athena`
- Log Stream: Per ECS task
- Retention: 7 days (configurable)

### Application Logging

All services include debug logging:

```python
print(f"[DEBUG] Query execution ID: {query_execution_id}")
print(f"[DEBUG] Query status: {status}")
print(f"[ERROR] Query FAILED: {error_message}")
```

### Metrics to Monitor
- Query execution time
- Token balance trends
- API response times
- Error rates by endpoint
- AWS service call counts

---

## Future Enhancements

### Planned Features
1. **Real-time Token Tracking**
   - WebSocket support for live updates
   - Push notifications for token thresholds

2. **Advanced Analytics**
   - Predictive consumption modeling
   - Optimization recommendations
   - Seasonal pattern detection

3. **Multi-tenancy**
   - User authentication
   - Organization-level data isolation
   - Role-based access control

4. **Caching Layer**
   - Redis for frequently accessed data
   - Materialized views in Athena
   - Query result caching

5. **Testing**
   - Unit tests with pytest
   - Integration tests
   - Load testing

---

## Support & Maintenance

### Logs Access
```bash
# View ECS logs
aws logs tail /ecs/fastapi-athena --follow --region us-west-2

# View specific task logs
aws logs get-log-events \
  --log-group-name /ecs/fastapi-athena \
  --log-stream-name <stream-name>
```

### Common Issues

**1. Athena Query Timeout**
- Increase `max_wait` in `athena.py`
- Optimize query with better filters
- Add indexes to table

**2. Lambda Timeout**
- Increase timeout in `lambda_service.py`
- Optimize Lambda function code
- Check Lambda concurrency limits

**3. Bedrock Rate Limiting**
- Implement exponential backoff
- Request quota increase
- Cache AI responses

---

## Contact & Resources

### Documentation
- **API Docs:** `/docs` (Swagger UI)
- **Alternative Docs:** `/redoc`
- **ECS Deployment:** `ECS_DEPLOYMENT.md`

### AWS Resources
- **Region:** us-west-2 (Oregon)
- **ECR Repository:** backend-hackathon
- **ECS Cluster:** fastapi-cluster
- **Athena Database:** peak_pilot
- **Athena Table:** v_metering_data_demo

### External Services
- **Lambda Function:** https://hq5lp4x4aizew2dibhahbzitay0alcfi.lambda-url.us-west-2.on.aws/
- **Bedrock Model:** Claude 3.5 Sonnet v2

---

## Version History

### v1.0.0 (Current)
- Initial release
- Athena integration
- Bedrock AI integration
- Lambda chatbot integration
- Token calculation system
- ECS deployment support

---

## License

[Add your license information here]

---

## Contributors

[Add contributor information here]

---

**End of Documentation**
