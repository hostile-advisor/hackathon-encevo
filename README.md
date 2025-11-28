# PeakPilot Backend API

A FastAPI-based backend service for the PeakPilot energy management application. Provides metering data access, AI-powered consumption analysis, and token-based penalty compensation tracking.

## 🎯 Quick Start

```bash
# Clone and start
git clone <repository-url>
cd hackathon-encevo
docker-compose up --build

# Access API
open http://localhost:8000/docs
```

## 📋 Features

- ✅ **AWS Athena Integration** - Query metering data from serverless SQL database
- ✅ **Amazon Bedrock AI** - Claude 3.5 Sonnet for consumption analysis
- ✅ **AWS Lambda Integration** - External AI chatbot service
- ✅ **Token System** - Real-time penalty compensation tracking
- ✅ **Repository Pattern** - Clean data access architecture
- ✅ **Docker Support** - Containerized deployment
- ✅ **ECS Deployment** - Production-ready AWS infrastructure
- ✅ **Auto-generated Docs** - Interactive Swagger UI

## 🏗️ Architecture

```
Frontend → FastAPI Backend → AWS Athena (Metering Data)
                           → Amazon Bedrock (AI Analysis)
                           → AWS Lambda (External Chatbot)
```

### Complete Data Flow

```mermaid
graph TB
    subgraph "Frontend Application"
        UI[React/Next.js UI]
    end

    subgraph "FastAPI Backend - Docker Container"
        API[API Layer<br/>FastAPI Endpoints]
        
        subgraph "Endpoints"
            EP1[/api/metering-data]
            EP2[/api/chatbot/ask]
            EP3[/api/bedrock/ask]
        end
        
        subgraph "Service Layer"
            BS[Bedrock Service<br/>Claude 3.5 Sonnet]
            LS[Lambda Service<br/>External AI]
        end
        
        subgraph "Repository Layer"
            MDR[Metering Data Repository<br/>Query Builder]
        end
        
        subgraph "Database Layer"
            AS[Athena Service<br/>Query Executor]
        end
    end

    subgraph "AWS Cloud Services"
        ATH[(AWS Athena<br/>peak_pilot.v_metering_data_demo)]
        BED[Amazon Bedrock<br/>Claude 3.5 Sonnet v2]
        LAM[AWS Lambda Function<br/>AI Chatbot]
        S3[(S3 Bucket<br/>Query Results)]
    end

    %% User Flow 1: Get Metering Data
    UI -->|1. GET /metering-data<br/>?metering_point_code=XXX| EP1
    EP1 -->|2. Query Request| MDR
    MDR -->|3. Build WHERE Clause<br/>TIMESTAMP casting| AS
    AS -->|4. Execute SQL Query| ATH
    ATH -->|5. Store Results| S3
    ATH -->|6. Return Data| AS
    AS -->|7. Parse to DataFrame| MDR
    MDR -->|8. Map to Dict| EP1
    EP1 -->|9. Calculate Tokens<br/>dailyConsumption<br/>tokensGained<br/>tokensSpent<br/>penalties| UI

    %% User Flow 2: Lambda Chatbot
    UI -->|1. POST /chatbot/ask<br/>{question, metering_point_code}| EP2
    EP2 -->|2. Map to podId| LS
    LS -->|3. HTTP POST<br/>via httpx| LAM
    LAM -->|4. AI Analysis| LS
    LS -->|5. Return Result| EP2
    EP2 -->|6. Format Response| UI

    %% User Flow 3: Bedrock AI
    UI -->|1. POST /bedrock/ask<br/>{question, metering_point_code}| EP3
    EP3 -->|2. Fetch Context| BS
    BS -->|3. Get 30 Days Data| MDR
    MDR -->|4. Query Athena| AS
    AS -->|5. Execute Query| ATH
    ATH -->|6. Return Records| AS
    AS -->|7. Parse Data| MDR
    MDR -->|8. Return List| BS
    BS -->|9. Calculate Stats<br/>Build Prompt<br/>+ PeakPilot Context<br/>+ Token Rules<br/>+ Metering Data| BED
    BED -->|10. AI Response| BS
    BS -->|11. Format Answer| EP3
    EP3 -->|12. Return Insights| UI

    %% Styling
    classDef frontend fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef api fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef service fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef repo fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef db fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef aws fill:#e3f2fd,stroke:#0d47a1,stroke-width:3px
    
    class UI frontend
    class API,EP1,EP2,EP3 api
    class BS,LS service
    class MDR repo
    class AS db
    class ATH,BED,LAM,S3 aws
```

### Data Flow Details

**Flow 1: Metering Data Retrieval**
1. Frontend requests consumption data with filters (metering point, date range)
2. API endpoint validates request parameters
3. Repository builds SQL WHERE clause with TIMESTAMP casting
4. Athena Service executes query with polling mechanism
5. Athena returns results via S3
6. Data parsed to DataFrame then converted to dictionary
7. API calculates real-time token metrics
8. Response formatted for frontend visualization

**Flow 2: Lambda Chatbot**
1. User asks question via chatbot interface
2. FastAPI maps metering_point_code to podId
3. Async HTTP call to Lambda function URL
4. Lambda processes question with external AI
5. Results returned through httpx client
6. Response formatted and sent to frontend

**Flow 3: Bedrock AI Analysis**
1. User asks analytical question
2. Service fetches 30 days of historical data
3. Repository queries Athena for metering records
4. Statistical analysis performed (min/max/avg load, token totals)
5. Comprehensive prompt built with:
   - PeakPilot product context
   - Token system rules
   - Historical data summary
   - User's question
6. Claude 3.5 Sonnet generates insights
7. AI response with usage metrics returned to user

## 📁 Project Structure

```
hackathon-encevo/
├── app/
│   ├── api/endpoints/        # REST endpoints
│   │   ├── metering_data.py  # Metering data API
│   │   ├── chatbot.py        # Lambda chatbot
│   │   └── bedrock.py        # Bedrock AI
│   ├── services/             # Business logic
│   │   ├── bedrock_service.py
│   │   └── lambda_service.py
│   ├── repositories/         # Data access
│   │   └── metering_data_repository.py
│   ├── models/               # Pydantic schemas
│   ├── db/                   # Athena client
│   └── core/                 # Configuration
├── scripts/                  # Data processing scripts
├── docker-compose.yml        # Local development
├── Dockerfile                # Container definition
├── push-to-ecr.sh           # ECR deployment
└── deploy-to-ecs.sh         # ECS deployment
```

## 🚀 Installation & Setup

### Prerequisites

- Docker & Docker Compose
- Python 3.9+ (for local development)
- AWS Account with credentials
- AWS CLI (for ECS deployment)

### Local Development with Docker

1. **Clone Repository**
```bash
git clone <repository-url>
cd hackathon-encevo
```

2. **Configure Environment**

Edit `docker-compose.yml` with your AWS credentials:
```yaml
environment:
  - AWS_ACCESS_KEY_ID=your_access_key
  - AWS_SECRET_ACCESS_KEY=your_secret_key
  - AWS_REGION=us-west-2
  - ATHENA_DATABASE=peak_pilot
  - ATHENA_TABLE=v_metering_data_demo
  - ATHENA_OUTPUT_LOCATION=s3://your-bucket/results/
```

3. **Start Application**
```bash
docker-compose up --build
```

4. **Access API**
- API Base: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Local Development without Docker

1. **Create Virtual Environment**
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Set Environment Variables**
```bash
export AWS_ACCESS_KEY_ID="your_key"
export AWS_SECRET_ACCESS_KEY="your_secret"
export AWS_REGION="us-west-2"
export ATHENA_DATABASE="peak_pilot"
export ATHENA_TABLE="v_metering_data_demo"
export ATHENA_OUTPUT_LOCATION="s3://your-bucket/results/"
export ATHENA_WORKGROUP="athenaSQL"
export ATHENA_CATALOG="awsdatacatalog"
```

4. **Run Application**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📡 API Endpoints

### 1. Metering Data

**GET** `/api/metering-data/`

Get consumption data with token tracking in frontend format.

```bash
curl -X GET "http://localhost:8000/api/metering-data/?metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00012&start_time=2022-01-01%2000:00:00&end_time=2022-01-01%2023:59:59"
```

**Response:**
```json
{
  "dailyConsumption": [1.6072, 1.4296, ...],
  "tokensGained": [0, 0, 1, 1, ...],
  "tokensSpent": [0, 0, -20, -40, ...],
  "penalties": [false, false, true, ...],
  "threshold": 3.0,
  "metadata": {
    "date": "2022-01-01",
    "unit": "kW",
    "interval": "quarter-hour",
    "totalIntervals": 96
  }
}
```

### 2. AI Chatbot (Lambda)

**POST** `/api/chatbot/ask`

Ask consumption questions via Lambda function.

```bash
curl -X POST "http://localhost:8000/api/chatbot/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How can I reduce my energy costs?"
  }'
```

**All parameters optional except `question`:**
- `metering_point_code` (optional)
- `from` (optional)
- `to` (optional)  
- `pRefKw` (optional)
- `question` (required)

### 3. Amazon Bedrock AI

**POST** `/api/bedrock/ask`

Get AI insights with comprehensive PeakPilot context.

```bash
curl -X POST "http://localhost:8000/api/bedrock/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What patterns do you see in my consumption?",
    "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00048"
  }'
```

**Features:**
- Automatic 30-day data fetching
- PeakPilot product context injection
- Token system explanation included
- Statistical analysis

## 🧪 Testing the API

### Using Swagger UI

1. Navigate to http://localhost:8000/docs
2. Click "Try it out" on any endpoint
3. Fill in parameters
4. Click "Execute"

### Using cURL

**Test Metering Data:**
```bash
curl -X GET "http://localhost:8000/api/metering-data/?metering_point_code=LU_ENO_DELPHI_LU_virtual_ind_00012"
```

**Test Bedrock AI:**
```bash
curl -X POST "http://localhost:8000/api/bedrock/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain the token system", "metering_point_code": "LU_ENO_DELPHI_LU_virtual_ind_00048"}'
```

**Test Chatbot:**
```bash
curl -X POST "http://localhost:8000/api/chatbot/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "Show me my peak consumption times"}'
```

### Health Checks

```bash
# General health
curl http://localhost:8000/

# Bedrock health
curl http://localhost:8000/api/bedrock/health

# Chatbot health
curl http://localhost:8000/api/chatbot/health
```

## 📊 Data Processing Scripts

Process raw metering data with token calculations.

### 1. Process Raw Data

```bash
cd scripts
python3 process_demo_data.py
```

**Input:** `demo_data.csv` (metering_point_code, ts, load)

**Output:** `demo_data_processed.csv` with:
- reference_power (3.0 kW)
- exceeding_pref (load > 3)
- token_gained (1 if load < 3 during busy hours)
- token_price (40 busy, 20 non-busy)

### 2. Add Token Tracking

```bash
cd scripts
python3 add_token_tracking.py
```

**Input:** `demo_data_processed.csv`

**Output:** `demo_data_with_tokens.csv` with:
- cumulative_tokens (running balance)
- token_spent (tokens used to cover penalties)
- covering_exceedance (penalty compensated by tokens)

## 🚢 Deployment

### Deploy to AWS ECS

1. **Push to ECR**
```bash
./push-to-ecr.sh
```

This builds and pushes the Docker image to Amazon ECR.

2. **Deploy to ECS**
```bash
./deploy-to-ecs.sh
```

This creates/updates:
- ECS Cluster: `fastapi-cluster`
- ECS Service: `fastapi-athena-service`
- Task Definition with environment variables

3. **Access Production API**
```bash
# Get task public IP
aws ecs list-tasks --cluster fastapi-cluster --region us-west-2
aws ecs describe-tasks --cluster fastapi-cluster --tasks <task-arn> --region us-west-2

# Access at
http://<public-ip>:8000/docs
```

### ECR Repository

```
859558924061.dkr.ecr.us-west-2.amazonaws.com/backend-hackathon
```

### ECS Configuration

- **CPU:** 256 units (0.25 vCPU)
- **Memory:** 512 MB
- **Launch Type:** Fargate
- **Platform:** linux/amd64

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `AWS_REGION` | AWS region | `us-west-2` |
| `AWS_ACCESS_KEY_ID` | AWS access key | `AKIA...` |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | `your-secret` |
| `ATHENA_DATABASE` | Athena database name | `peak_pilot` |
| `ATHENA_TABLE` | Athena table name | `v_metering_data_demo` |
| `ATHENA_CATALOG` | Athena catalog | `awsdatacatalog` |
| `ATHENA_OUTPUT_LOCATION` | S3 results bucket | `s3://query-results-wth` |
| `ATHENA_WORKGROUP` | Athena workgroup | `athenaSQL` |
| `ALLOWED_ORIGINS` | CORS origins | `["*"]` |
| `DEBUG` | Debug mode | `true` / `false` |

### Configuration Files

- **Local:** `docker-compose.yml`
- **Production:** `ecs-task-definition.json`
- **Example:** `.env.example`

## 🏛️ Database Schema

### Athena Table: `v_metering_data_demo`

| Column | Type | Description |
|--------|------|-------------|
| `metering_point_code` | VARCHAR | Metering point ID |
| `ts` | TIMESTAMP(3) | Measurement time (15-min) |
| `load` | DOUBLE | Power consumption (kW) |
| `token_gained` | INTEGER | Tokens earned (0 or 1) |
| `token_price` | INTEGER | Penalty cost (20 or 40) |
| `reference_power` | DOUBLE | P-Ref threshold (3.0) |
| `exceeding_pref` | BOOLEAN | Load > P-Ref |
| `cumulative_tokens` | INTEGER | Token balance |
| `token_spent` | INTEGER | Tokens used |
| `covering_exceedance` | BOOLEAN | Penalty covered |

### Token System Rules

**Busy Hours:**
- Morning: 6:00 AM - 9:00 AM
- Evening: 6:00 PM - 10:00 PM

**Token Collection:**
- Earn 1 token per 15-min when load < P-Ref during busy hours

**Token Spending:**
- Non-busy: 20 tokens per 15-min penalty
- Busy: 40 tokens per 15-min penalty
- Only spend when: cumulative ≥ price AND load > P-Ref

## 🔍 Monitoring & Debugging

### View Logs

**Docker Compose:**
```bash
docker-compose logs -f
```

**ECS CloudWatch:**
```bash
aws logs tail /ecs/fastapi-athena --follow --region us-west-2
```

### Common Issues

**1. Athena Query Fails**
```
[ERROR] Query FAILED: COLUMN_NOT_FOUND
```
- Check table name in config
- Verify column exists in Athena table
- Check AWS credentials

**2. Lambda Timeout**
```
Lambda request timed out after 30 seconds
```
- Check Lambda function is running
- Verify Lambda URL is correct
- Increase timeout in `lambda_service.py`

**3. Bedrock Access Denied**
```
Failed to call Bedrock: AccessDeniedException
```
- Check AWS credentials have Bedrock permissions
- Verify model ID is correct for region
- Ensure Bedrock is enabled in AWS account

## 📚 Additional Documentation

- **Full Project Docs:** [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md)
- **ECS Deployment:** [ECS_DEPLOYMENT.md](ECS_DEPLOYMENT.md)

## 🛠️ Technology Stack

- **Framework:** FastAPI 0.104.1
- **Database:** AWS Athena (serverless SQL)
- **AI:** Amazon Bedrock (Claude 3.5 Sonnet)
- **Integration:** AWS Lambda, httpx
- **Data:** Pandas 2.1.4, boto3 1.34.34
- **Container:** Docker, Amazon ECR
- **Orchestration:** Amazon ECS Fargate
- **Server:** Uvicorn 0.24.0

## 🤝 Contributing

This is a hackathon project for PeakPilot energy management.

## 📄 License

MIT
