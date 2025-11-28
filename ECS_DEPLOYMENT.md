# Deploying FastAPI Athena to AWS ECS

This guide walks you through deploying your FastAPI application to AWS ECS (Elastic Container Service).

## Prerequisites

1. AWS CLI installed and configured with credentials
2. Docker installed locally
3. Your AWS Account ID
4. Appropriate IAM permissions for ECR, ECS, and CloudWatch

## Quick Start

### Option 1: Use the automated script

1. **Update your AWS Account ID** in the script:
   ```bash
   ./push-to-ecr.sh YOUR_ACCOUNT_ID
   ```

2. **Update the ECS task definition** (`ecs-task-definition.json`):
   - Replace `YOUR_ACCOUNT_ID` with your actual AWS account ID
   - Update IAM role ARNs if you have custom roles

3. **Run the full deployment**:
   ```bash
   chmod +x deploy-to-ecs.sh
   ./deploy-to-ecs.sh
   ```

### Option 2: Manual step-by-step

#### Step 1: Create ECR Repository

```bash
aws ecr create-repository \
  --repository-name fastapi-athena \
  --region us-west-2
```

#### Step 2: Build and Push Docker Image

```bash
# Get your AWS Account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Login to ECR
aws ecr get-login-password --region us-west-2 | \
  docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com

# Build the image
docker build -t fastapi-athena:latest .

# Tag the image
docker tag fastapi-athena:latest \
  ${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com/fastapi-athena:latest

# Push to ECR
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com/fastapi-athena:latest
```

#### Step 3: Create IAM Roles

You need two IAM roles:

**1. ECS Task Execution Role** (for pulling images and writing logs):
```bash
aws iam create-role \
  --role-name ecsTaskExecutionRole \
  --assume-role-policy-document file://trust-policy.json

aws iam attach-role-policy \
  --role-name ecsTaskExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
```

**2. ECS Task Role** (for application to access AWS services like Athena):
```bash
aws iam create-role \
  --role-name ecsTaskRole \
  --assume-role-policy-document file://trust-policy.json

# Attach policies for Athena, S3, etc.
aws iam attach-role-policy \
  --role-name ecsTaskRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonAthenaFullAccess
```

#### Step 4: Create CloudWatch Log Group

```bash
aws logs create-log-group \
  --log-group-name /ecs/fastapi-athena \
  --region us-west-2
```

#### Step 5: Register Task Definition

Update `ecs-task-definition.json` with your account ID and image URI, then:

```bash
aws ecs register-task-definition \
  --cli-input-json file://ecs-task-definition.json \
  --region us-west-2
```

#### Step 6: Create ECS Cluster

```bash
aws ecs create-cluster \
  --cluster-name fastapi-cluster \
  --region us-west-2
```

#### Step 7: Create ECS Service

```bash
aws ecs create-service \
  --cluster fastapi-cluster \
  --service-name fastapi-athena-service \
  --task-definition fastapi-athena-task \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --region us-west-2
```

**Note**: Replace `subnet-xxx`, `subnet-yyy`, and `sg-xxx` with your actual VPC subnet and security group IDs.

## Configuration

### Environment Variables

The following environment variables are configured in the ECS task definition:

- `AWS_REGION`: us-west-2
- `ATHENA_DATABASE`: peak_pilot
- `ATHENA_TABLE`: token_and_loadcurve
- `ATHENA_CATALOG`: awsdatacatalog
- `ATHENA_WORKGROUP`: athenaSQL
- `ATHENA_OUTPUT_LOCATION`: s3://query-results-wth

### Security Considerations

**Important**: The current configuration includes AWS credentials in the task definition. For production:

1. **Remove hardcoded credentials** from task definition
2. **Use IAM roles** instead (Task Role should have Athena permissions)
3. **Use AWS Secrets Manager** for sensitive values
4. **Update security groups** to restrict access

### Updating the Service

After pushing a new image:

```bash
# Update the service to use the new task definition
aws ecs update-service \
  --cluster fastapi-cluster \
  --service fastapi-athena-service \
  --force-new-deployment \
  --region us-west-2
```

## Monitoring

### View Logs

```bash
aws logs tail /ecs/fastapi-athena --follow --region us-west-2
```

### Check Service Status

```bash
aws ecs describe-services \
  --cluster fastapi-cluster \
  --services fastapi-athena-service \
  --region us-west-2
```

## Accessing Your Application

Once deployed:
1. Find your task's public IP in the ECS console
2. Access your API at `http://PUBLIC_IP:8000`
3. View API docs at `http://PUBLIC_IP:8000/docs`

For production, set up an Application Load Balancer (ALB) with HTTPS.

## Troubleshooting

### Task fails to start
- Check CloudWatch logs: `/ecs/fastapi-athena`
- Verify IAM roles have correct permissions
- Check security group allows outbound traffic

### Can't access the application
- Verify security group allows inbound traffic on port 8000
- Check if task has a public IP assigned
- Ensure subnets have internet gateway attached

### Image pull errors
- Verify ECR repository exists
- Check task execution role has ECR pull permissions
- Ensure region matches in all configurations

## Cost Optimization

- Use Fargate Spot for non-production environments
- Enable auto-scaling based on CPU/memory metrics
- Use smaller task sizes (256 CPU, 512 MB) for light workloads

## Next Steps

1. Set up Application Load Balancer for better traffic management
2. Configure auto-scaling policies
3. Set up CI/CD pipeline for automated deployments
4. Implement health checks
5. Use AWS Secrets Manager for credentials
6. Configure custom domain with Route 53
