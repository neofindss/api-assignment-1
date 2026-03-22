@echo off
REM Quick AWS Deployment Setup Script for Windows
REM Automates common setup tasks for AWS deployment

setlocal enabledelayedexpansion

echo.
echo ==================================
echo AWS Deployment Setup Script
echo ==================================
echo.

REM Check prerequisites
echo Checking prerequisites...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python not installed. Please install Python 3.8+
    pause
    exit /b 1
)
echo OK Python found

REM Check boto3
python -c "import boto3" >nul 2>&1
if errorlevel 1 (
    echo Installing boto3...
    pip install boto3 >nul 2>&1
)
echo OK boto3 installed

REM Check AWS CLI
aws --version >nul 2>&1
if errorlevel 1 (
    echo X AWS CLI not installed. Please install it first.
    echo   Visit: https://aws.amazon.com/cli/
    pause
    exit /b 1
)
echo OK AWS CLI found

echo.

REM Configure AWS credentials
echo ==================================
echo Step 1: Configure AWS Credentials
echo ==================================
echo.

REM Check if credentials exist
if exist "%USERPROFILE%\.aws\credentials" (
    echo OK AWS credentials found
    echo.
    echo Current credentials:
    aws sts get-caller-identity
) else (
    echo X AWS credentials not configured
    echo Please configure AWS CLI:
    echo.
    echo   aws configure
    echo.
    echo You'll need:
    echo   - AWS Access Key ID
    echo   - AWS Secret Access Key
    echo   - Default region (us-east-1 recommended)
    echo   - Default output format (json)
    pause
    exit /b 1
)

echo.

REM Set environment variables
echo ==================================
echo Step 2: Set Environment Variables
echo ==================================
echo.

set /p STUDENT_ID="Enter your Student ID (e.g., student123): "
set /p AWS_REGION="Enter AWS region (default: us-east-1): "

if "!AWS_REGION!"=="" (
    set AWS_REGION=us-east-1
)

echo.
echo Environment variables set:
echo   STUDENT_ID: !STUDENT_ID!
echo   AWS_REGION: !AWS_REGION!

echo.

REM Test local API endpoints
echo ==================================
echo Step 3: Test Local API Endpoints
echo ==================================
echo.

python infrastructure\test_api.py

echo.

REM Ask for deployment confirmation
echo ==================================
echo Step 4: Deploy AWS Infrastructure
echo ==================================
echo.

set /p DEPLOY_CONFIRM="Ready to deploy to AWS? (yes/no): "

if /i not "!DEPLOY_CONFIRM!"=="yes" (
    echo Deployment cancelled.
    pause
    exit /b 0
)

echo.
echo Starting deployment...
echo.

REM Run deployment
python infrastructure\deploy_aws.py

if errorlevel 1 (
    echo.
    echo X Deployment failed. Check logs:
    echo   type infrastructure\deployment.log
    pause
    exit /b 1
)

echo.
echo OK Deployment completed successfully!
echo.
echo Next steps:
echo 1. Wait 5 minutes for all services to be fully available
echo 2. Check AWS Console to verify resources:
echo    - S3 buckets
echo    - Lambda functions
echo    - API Gateway
echo    - Step Functions
echo    - EventBridge rules
echo 3. Test API endpoints from the AWS Console
echo 4. Monitor CloudWatch logs
echo 5. Create CloudWatch dashboard
echo.

echo Setup complete!
pause

endlocal
