#!/bin/bash

# ML Pipeline Setup Script
# Sets up AWS resources and configures the environment

set -e

echo "ML Pipeline - AWS Setup Script"
echo "=============================="

# Check prerequisites
if ! command -v aws &> /dev/null; then
    echo "ERROR: AWS CLI not found. Please install AWS CLI."
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.9+"
    exit 1
fi

# Get configuration
read -p "Enter Student ID: " STUDENT_ID
read -p "Enter AWS Region (default: us-east-1): " AWS_REGION
AWS_REGION=${AWS_REGION:-us-east-1}
read -p "Enter Environment (dev/staging/prod, default: dev): " ENVIRONMENT
ENVIRONMENT=${ENVIRONMENT:-dev}

echo "Configuration:"
echo "  Student ID: $STUDENT_ID"
echo "  AWS Region: $AWS_REGION"
echo "  Environment: $ENVIRONMENT"
echo ""

# Update config files
echo "Updating configuration files..."
sed -i "s/STUDENT_ID/$STUDENT_ID/g" config/aws_config.json
sed -i "s/us-east-1/$AWS_REGION/g" config/aws_config.json
sed -i "s/us-east-1/$AWS_REGION/g" infrastructure/cloudformation_template.yaml

# Create S3 bucket
BUCKET_NAME="ml-pipeline-${STUDENT_ID}-${ENVIRONMENT}"
echo "Creating S3 bucket: $BUCKET_NAME"
aws s3 mb "s3://$BUCKET_NAME" \
    --region "$AWS_REGION" \
    2>/dev/null || echo "Bucket already exists"

# Upload config files to S3
echo "Uploading configuration files to S3..."
aws s3 cp config/aws_config.json "s3://$BUCKET_NAME/config/aws_config.json" \
    --region "$AWS_REGION"

# Create IAM roles (using CloudFormation is recommended)
echo "Creating IAM roles and policies..."
aws iam create-role \
    --role-name "ml-pipeline-lambda-role-${STUDENT_ID}" \
    --assume-role-policy-document file://scripts/lambda_trust_policy.json \
    2>/dev/null || echo "Role already exists"

# Deploy Lambda functions
echo "Deploying Lambda functions..."
cd api/
zip -q lambda_metrics.zip lambda_metrics.py
zip -q lambda_pipeline_status.zip lambda_pipeline_status.py

aws lambda create-function \
    --function-name "ml-get-model-metrics" \
    --runtime python3.11 \
    --role "arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):role/ml-pipeline-lambda-role-${STUDENT_ID}" \
    --handler lambda_metrics.lambda_handler \
    --zip-file fileb://lambda_metrics.zip \
    --region "$AWS_REGION" \
    2>/dev/null || echo "Function already exists"

aws lambda create-function \
    --function-name "ml-get-pipeline-status" \
    --runtime python3.11 \
    --role "arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):role/ml-pipeline-lambda-role-${STUDENT_ID}" \
    --handler lambda_pipeline_status.lambda_handler \
    --zip-file fileb://lambda_pipeline_status.zip \
    --region "$AWS_REGION" \
    2>/dev/null || echo "Function already exists"

rm -f lambda_metrics.zip lambda_pipeline_status.zip
cd ..

echo ""
echo "✅ AWS Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Run data pipeline: python src/etl.py"
echo "2. Train models: python src/model_trainer.py"
echo "3. Test APIs: python scripts/test_apis.py"
echo ""
