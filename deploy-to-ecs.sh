#!/bin/bash

# Configuration
AWS_REGION="us-west-2"
AWS_ACCOUNT_ID="YOUR_ACCOUNT_ID"  # Replace with your AWS account ID
ECR_REPOSITORY="fastapi-athena"
IMAGE_TAG="latest"
CLUSTER_NAME="fastapi-cluster"
SERVICE_NAME="fastapi-athena-service"
TASK_FAMILY="fastapi-athena-task"

echo "=== AWS ECS Deployment Script ==="
echo ""

# Step 1: Create ECR repository if it doesn't exist
echo "Step 1: Creating ECR repository..."
aws ecr describe-repositories --repository-names ${ECR_REPOSITORY} --region ${AWS_REGION} 2>/dev/null || \
aws ecr create-repository --repository-name ${ECR_REPOSITORY} --region ${AWS_REGION}

# Step 2: Login to ECR
echo "Step 2: Logging in to ECR..."
aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

# Step 3: Build Docker image
echo "Step 3: Building Docker image..."
docker build -t ${ECR_REPOSITORY}:${IMAGE_TAG} .

# Step 4: Tag the image
echo "Step 4: Tagging image..."
docker tag ${ECR_REPOSITORY}:${IMAGE_TAG} ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPOSITORY}:${IMAGE_TAG}

# Step 5: Push to ECR
echo "Step 5: Pushing image to ECR..."
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPOSITORY}:${IMAGE_TAG}

# Step 6: Create CloudWatch log group
echo "Step 6: Creating CloudWatch log group..."
aws logs create-log-group --log-group-name /ecs/fastapi-athena --region ${AWS_REGION} 2>/dev/null || echo "Log group already exists"

# Step 7: Register task definition (update the JSON file with your account ID first)
echo "Step 7: Registering task definition..."
echo "NOTE: Please update ecs-task-definition.json with your AWS_ACCOUNT_ID before proceeding"
read -p "Press enter to continue..."
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json --region ${AWS_REGION}

# Step 8: Create ECS cluster if it doesn't exist
echo "Step 8: Creating ECS cluster..."
aws ecs create-cluster --cluster-name ${CLUSTER_NAME} --region ${AWS_REGION} 2>/dev/null || echo "Cluster already exists"

echo ""
echo "=== Deployment Complete ==="
echo "Next steps:"
echo "1. Create an ECS service manually in the AWS Console or use the AWS CLI"
echo "2. Set up Application Load Balancer if needed"
echo "3. Configure security groups to allow traffic on port 8000"
echo ""
echo "To create a service, run:"
echo "aws ecs create-service --cluster ${CLUSTER_NAME} --service-name ${SERVICE_NAME} \\"
echo "  --task-definition ${TASK_FAMILY} --desired-count 1 --launch-type FARGATE \\"
echo "  --network-configuration 'awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}'"
