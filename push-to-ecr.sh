#!/bin/bash

# Simple script to build and push to ECR
# Configuration
AWS_REGION="us-west-2"
AWS_ACCOUNT_ID="859558924061"  # Pass as first argument or replace with your account ID
ECR_REPOSITORY="backend-hackathon"
IMAGE_TAG="latest"  # Pass as second argument or defaults to 'latest'
# Set these as environment variables or use AWS CLI profile
# AWS_ACCESS_KEY_ID="YOUR_AWS_ACCESS_KEY_ID"
# AWS_SECRET_ACCESS_KEY="YOUR_AWS_SECRET_ACCESS_KEY"

if [ "$AWS_ACCOUNT_ID" = "YOUR_ACCOUNT_ID" ]; then
    echo "Error: Please provide your AWS Account ID as the first argument"
    echo "Usage: ./push-to-ecr.sh <AWS_ACCOUNT_ID> [IMAGE_TAG]"
    exit 1
fi

echo "Building and pushing to ECR..."
echo "Account ID: ${AWS_ACCOUNT_ID}"
echo "Region: ${AWS_REGION}"
echo "Repository: ${ECR_REPOSITORY}"
echo "Tag: ${IMAGE_TAG}"
echo ""

#859558924061.dkr.ecr.us-west-2.amazonaws.com/backend-hackathon
# Create repository if it doesn't exist
aws ecr describe-repositories --repository-names ${ECR_REPOSITORY} --region ${AWS_REGION} 2>/dev/null || \
aws ecr create-repository --repository-name ${ECR_REPOSITORY} --region ${AWS_REGION}

# Login to ECR
echo "Logging in to ECR..."
aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

# Build image for AMD64 platform (required for ECS Fargate)
echo "Building Docker image for linux/amd64..."
docker buildx build --platform linux/amd64 -t ${ECR_REPOSITORY}:${IMAGE_TAG} .

# Tag image
echo "Tagging image..."
docker tag ${ECR_REPOSITORY}:${IMAGE_TAG} ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPOSITORY}:${IMAGE_TAG}

# Push to ECR
echo "Pushing to ECR..."
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPOSITORY}:${IMAGE_TAG}

echo ""
echo "✅ Image pushed successfully!"
echo "Image URI: ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPOSITORY}:${IMAGE_TAG}"
