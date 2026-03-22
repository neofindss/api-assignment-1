#!/usr/bin/env bash
# Quick AWS Deployment Setup Script
# Automates common setup tasks for AWS deployment

set -e

echo "=================================="
echo "AWS Deployment Setup Script"
echo "=================================="
echo ""

# Check prerequisites
echo "✓ Checking prerequisites..."

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not installed. Please install it first."
    echo "   Visit: https://aws.amazon.com/cli/"
    exit 1
fi

# Check Python
if ! command -v python &> /dev/null; then
    echo "❌ Python not installed. Please install Python 3.8+"
    exit 1
fi

# Check boto3
python -c "import boto3" 2>/dev/null || {
    echo "❌ boto3 not installed. Installing..."
    pip install boto3
}

echo "✓ All prerequisites met"
echo ""

# Configure AWS credentials
echo "=================================="
echo "Step 1: Configure AWS Credentials"
echo "=================================="
echo ""

# Check if credentials exist
if [ -f ~/.aws/credentials ]; then
    echo "✓ AWS credentials found"
    echo ""
    echo "Current credentials:"
    aws sts get-caller-identity
else
    echo "❌ AWS credentials not configured"
    echo "Please configure AWS CLI:"
    echo ""
    echo "  aws configure"
    echo ""
    echo "You'll need:"
    echo "  - AWS Access Key ID"
    echo "  - AWS Secret Access Key"
    echo "  - Default region (us-east-1 recommended)"
    echo "  - Default output format (json)"
    exit 1
fi

echo ""

# Set environment variables
echo "=================================="
echo "Step 2: Set Environment Variables"
echo "=================================="
echo ""

# Prompt for Student ID
read -p "Enter your Student ID (e.g., student123): " STUDENT_ID
export STUDENT_ID=$STUDENT_ID

# Prompt for AWS Region
read -p "Enter AWS region (default: us-east-1): " AWS_REGION
AWS_REGION=${AWS_REGION:-us-east-1}
export AWS_REGION=$AWS_REGION

echo ""
echo "Environment variables set:"
echo "  STUDENT_ID: $STUDENT_ID"
echo "  AWS_REGION: $AWS_REGION"

echo ""

# Test local API endpoints
echo "=================================="
echo "Step 3: Test Local API Endpoints"
echo "=================================="
echo ""

python infrastructure/test_api.py

if [ $? -ne 0 ]; then
    echo "⚠️  Some local tests failed. Continuing anyway..."
fi

echo ""

# Deploy AWS infrastructure
echo "=================================="
echo "Step 4: Deploy AWS Infrastructure"
echo "=================================="
echo ""

read -p "Ready to deploy to AWS? (yes/no): " DEPLOY_CONFIRM

if [ "$DEPLOY_CONFIRM" != "yes" ]; then
    echo "Deployment cancelled."
    exit 0
fi

echo ""
echo "Starting deployment..."
echo ""

python infrastructure/deploy_aws.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Deployment completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Wait 5 minutes for all services to be fully available"
    echo "2. Check AWS Console to verify resources:"
    echo "   - S3 buckets"
    echo "   - Lambda functions"
    echo "   - API Gateway"
    echo "   - Step Functions"
    echo "   - EventBridge rules"
    echo "3. Test API endpoints from the AWS Console"
    echo "4. Monitor CloudWatch logs"
    echo "5. Create CloudWatch dashboard"
    echo ""
else
    echo ""
    echo "❌ Deployment failed. Check logs:"
    echo "   cat infrastructure/deployment.log"
    exit 1
fi

echo ""
echo "Setup complete! 🎉"
