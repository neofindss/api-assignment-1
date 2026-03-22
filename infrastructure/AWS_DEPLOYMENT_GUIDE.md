# AWS Deployment Guide for ML Pipeline

**Assignment:** CCZG506 Assignment I - Cloud-Native ML Application  
**Date:** March 22, 2026  
**Status:** Deployment Phase

---

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [AWS Services Setup](#aws-services-setup)
4. [Deployment Steps](#deployment-steps)
5. [API Endpoints](#api-endpoints)
6. [Monitoring Dashboard](#monitoring-dashboard)
7. [Troubleshooting](#troubleshooting)
8. [Cleanup](#cleanup)

---

## 🏗️ Architecture Overview

### Cloud Infrastructure

The ML Pipeline consists of the following AWS services:

```
┌─────────────────────────────────────────────────────────────────┐
│                    AWS Cloud Environment                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐      ┌──────────────────┐(Every 3 mins)   │
│  │  EventBridge    │─────▶│  Step Functions  │◀──────────────┐  │
│  │  (Scheduler)    │      │  (Orchestrator)  │               │  │
│  └─────────────────┘      └──────────────────┘               │  │
│                                    │                         │  │
│                          ┌─────────┴──────────┐               │  │
│                          ▼                    ▼               │  │
│                    ┌───────────────┐  ┌───────────────┐     │  │
│                    │  Lambda:      │  │  Lambda:      │     │  │
│                    │  Metrics      │  │  Status       │     │  │
│                    └───────────────┘  └───────────────┘     │  │
│                          │                    │              │  │
│                          └─────────┬──────────┘              │  │
│                                    ▼                         │  │
│                          ┌─────────────────┐                 │  │
│                          │  API Gateway    │                 │  │
│                          │  (REST APIs)    │                 │  │
│                          └─────────────────┘                 │  │
│                                    │                         │  │
│        ┌──────────────────────────┼──────────────────────┐  │  │
│        ▼                          ▼                      ▼  │  │
│   ┌─────────┐            ┌──────────────┐       ┌────────┐│  │
│   │   S3    │            │  CloudWatch  │       │   SNS  ││  │
│   │ Bucket  │            │   (Logs)     │       │(Alerts)││  │
│   └─────────┘            └──────────────┘       └────────┘│  │
│                                                           │  │
└─────────────────────────────────────────────────────────────┘  │
                                                                  │
                    (Manual Trigger on Demand)                    │
                                                                  │
                         ┌──────────────────────────┐             │
                         │  Local Python Script     │             │
                         │  (Development/Testing)   │             │
                         └──────────────────────────┘             │
```

### Data Flow

```
Data Sources
    │
    ▼
┌──────────────────┐
│  S3: Raw Data    │
└──────────────────┘
    │
    ▼
┌──────────────────────────┐
│  ETL Pipeline (Lambda)   │  - Data Ingestion
│                          │  - Preprocessing
└──────────────────────────┘  - Normalization
    │                         - Encoding
    ▼
┌──────────────────┐
│  S3: Processed   │
└──────────────────┘
    │
    ▼
┌──────────────────────────┐
│  EDA Analysis (Lambda)   │  - Statistics
│                          │  - Correlations
└──────────────────────────┘  - Visualizations
    │
    ▼
┌──────────────────┐
│  S3: Models      │
└──────────────────┘
    │
    ▼
┌──────────────────────────┐
│  Model Training (Lambda) │  - Logistic Regression
│                          │  - Random Forest
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│  Evaluation (Lambda)     │  - Metrics Calculation
│                          │  - Model Comparison
└──────────────────────────┘
    │
    ▼
┌──────────────────────┐
│  CloudWatch Logs    │ ──▶ Monitoring Dashboard
│  & Metrics          │
└──────────────────────┘
```

---

## 📋 Prerequisites

### 1. AWS Account Setup

- [ ] AWS Account with appropriate permissions
- [ ] AWS CLI configured with credentials
- [ ] IAM user with policies for CloudFormation, Lambda, S3, etc.
- [ ] Virtual Lab access (for free tier)

### 2. Local Environment

- [ ] Python 3.8+
- [ ] boto3 installed: `pip install boto3`
- [ ] AWS CLI installed and configured
- [ ] Student ID available

### 3. Required Files

- [ ] `infrastructure/cloudformation_template.yaml`
- [ ] `infrastructure/step_functions_definition.json`
- [ ] `infrastructure/eventbridge_rule.json`
- [ ] `infrastructure/deploy_aws.py`
- [ ] `api/lambda_metrics.py`
- [ ] `api/lambda_pipeline_status.py`

---

## 🔧 AWS Services Setup

### Service 1: S3 (Simple Storage Service)

**Purpose:** Store raw data, processed data, models, and logs

**Resources Created:**
- `ml-pipeline-{StudentID}-dev` bucket
- Folders: `data/raw`, `data/processed`, `data/metadata`, `models`, `logs`

**IAM Permissions Required:**
```json
{
  "s3:GetObject": "Allow read access to data",
  "s3:PutObject": "Allow write access to data",
  "s3:ListBucket": "Allow listing objects"
}
```

---

### Service 2: Lambda (Serverless Compute)

**Purpose:** Execute data processing, model training, and API logic

**Functions:**
1. `ml-pipeline-metrics-{StudentID}` - Returns model metrics (2 API endpoint)
2. `ml-pipeline-status-{StudentID}` - Returns pipeline status (API endpoint)

**Configuration:**
- **Runtime:** Python 3.12
- **Memory:** 256 MB
- **Timeout:** 60 seconds
- **Environment Variables:**
  - `S3_BUCKET`: ml-pipeline-{StudentID}-dev
  - `METADATA_KEY`: models/model_metadata.json
  - `EVALUATION_KEY`: data/metadata/evaluation_report.json

---

### Service 3: API Gateway

**Purpose:** Expose Lambda functions as REST API endpoints

**Endpoints:**
```
GET /api/v1/models/metrics
  - Returns latest model metrics
  - Query param: model_name (optional)
  - Response: { accuracy, precision, recall, f1_score, timestamp }

GET /api/v1/pipeline/status
  - Returns pipeline execution status
  - Response: { status, last_execution, stages }
```

**Authentication:** API Key (optional for development)

---

### Service 4: Step Functions

**Purpose:** Orchestrate multi-step ML pipeline

**State Machine Workflow:**
1. ValidateInput - Validate data
2. IngestData - Load dataset from S3
3. PreprocessData - Clean & normalize
4. GenerateEDA - Create visualizations
5. LogMetrics - Record to CloudWatch

**Error Handling:**
- Retry logic (3 attempts, 2s interval, 2x backoff)
- Dead letter queue for failed executions
- SNS notifications

---

### Service 5: EventBridge (Scheduler)

**Purpose:** Trigger pipeline execution every 3 minutes

**Rule Configuration:**
- **Name:** `ml-pipeline-schedule-{StudentID}`
- **Schedule:** `rate(3 minutes)`
- **Target:** Step Functions state machine
- **Execution Role:** EventBridge → Step Functions

---

### Service 6: CloudWatch

**Purpose:** Monitor and log application behavior

**Features:**
- Log Groups for each component
- Custom metrics for pipeline execution
- Alarms for failure detection
- Dashboards for visualization

---

## 🚀 Deployment Steps

### Step 1: Verify Prerequisites

```bash
# Check AWS CLI installation
aws --version

# Check AWS credentials
aws sts get-caller-identity

# Verify Python and boto3
python --version
python -c "import boto3; print(boto3.__version__)"
```

### Step 2: Set Environment Variables

```bash
# Windows PowerShell
$env:AWS_REGION = "us-east-1"
$env:STUDENT_ID = "your-student-id"
$env:AWS_PROFILE = "default"

# Linux/macOS
export AWS_REGION="us-east-1"
export STUDENT_ID="your-student-id"
export AWS_PROFILE="default"
```

### Step 3: Run Local Tests

```bash
# Test API endpoints locally
python infrastructure/test_api.py

# Check outputs
cat infrastructure/api_tests.log
```

### Step 4: Deploy AWS Infrastructure

```bash
# Run deployment script
python infrastructure/deploy_aws.py

# Monitor deployment progress
tail -f infrastructure/deployment.log
```

**Deployment Timeline:**
- S3 Bucket: ~10 seconds
- CloudFormation Stack: ~2-3 minutes
- Lambda Functions: ~15 seconds
- API Gateway: ~10 seconds
- Step Functions: ~5 seconds
- EventBridge: ~5 seconds

**Total Time:** ~5-6 minutes

### Step 5: Verify Deployment

```bash
# Check S3 bucket
aws s3 ls s3://ml-pipeline-{STUDENT_ID}-dev/

# Check Lambda functions
aws lambda list-functions | grep ml-pipeline

# Check API Gateway
aws apigateway get-rest-apis

# Check Step Functions
aws stepfunctions list-state-machines

# Check EventBridge rules
aws events list-rules
```

### Step 6: Manual Trigger (Optional)

```bash
# Get State Machine ARN
STATE_MACHINE_ARN=$(aws stepfunctions list-state-machines \
  --query 'stateMachines[0].stateMachineArn' \
  --output text)

# Start execution
aws stepfunctions start-execution \
  --state-machine-arn $STATE_MACHINE_ARN \
  --input '{"execution_id": "manual-test-001"}'

# Check execution status
aws stepfunctions describe-execution \
  --execution-arn arn-from-above \
  --query 'status'
```

---

## 🔌 API Endpoints

### Endpoint 1: Get Model Metrics

**Request:**
```http
GET /api/v1/models/metrics?model_name=logistic_regression
Host: api-gateway-url
```

**Response:**
```json
{
  "statusCode": 200,
  "body": {
    "model": "logistic_regression",
    "accuracy": 0.9111,
    "precision": 0.9155,
    "recall": 0.9111,
    "f1_score": 0.9107,
    "timestamp": "2026-03-22T10:30:00Z"
  }
}
```

**cURL Example:**
```bash
curl -X GET "https://api-endpoint/api/v1/models/metrics" \
  -H "Content-Type: application/json"
```

---

### Endpoint 2: Get Pipeline Status

**Request:**
```http
GET /api/v1/pipeline/status
Host: api-gateway-url
```

**Response:**
```json
{
  "statusCode": 200,
  "body": {
    "pipeline_status": "success",
    "last_execution": "2026-03-22T10:30:00Z",
    "execution_id": "exec-abc123",
    "stages": {
      "data_ingestion": "success",
      "preprocessing": "success",
      "eda": "success",
      "model_training": "success",
      "evaluation": "success"
    }
  }
}
```

**cURL Example:**
```bash
curl -X GET "https://api-endpoint/api/v1/pipeline/status" \
  -H "Content-Type: application/json"
```

---

## 📊 Monitoring Dashboard

### CloudWatch Dashboard Setup

**Metrics to Display:**
1. Pipeline Execution Count (Lambda invocations)
2. Model Accuracy (Latest value)
3. Data Processing Time (Duration)
4. API Response Time (APIGateway)
5. Error Rate (Lambda errors)

**Create Dashboard:**
```bash
# Using AWS CLI
aws cloudwatch put-dashboard \
  --dashboard-name ML-Pipeline-Dashboard \
  --dashboard-body file://dashboard.json
```

**Dashboard JSON Template** (`infrastructure/dashboard.json`):
```json
{
  "widgets": [
    {
      "type": "metric",
      "properties": {
        "metrics": [
          ["MLPipeline/DataOps", "PipelineExecutionCount"],
          ["MLPipeline/Models", "ModelAccuracy"],
          ["MLPipeline/Performance", "DataProcessingTime"],
          ["AWS/Lambda", "Errors", {"stat": "Sum"}],
          ["AWS/ApiGateway", "Latency", {"stat": "Average"}]
        ],
        "period": 60,
        "stat": "Average",
        "region": "us-east-1",
        "title": "ML Pipeline Metrics"
      }
    }
  ]
}
```

---

## 🔍 Troubleshooting

### Issue 1: S3 Bucket Access Denied

**Symptoms:** Lambda functions cannot read data from S3

**Solution:**
```bash
# Verify IAM role has S3 permissions
aws iam get-role-policy --role-name ml-pipeline-lambda-role \
  --policy-name S3Access

# Check bucket policy
aws s3api get-bucket-policy --bucket ml-pipeline-{STUDENT_ID}-dev
```

---

### Issue 2: Lambda Timeout

**Symptoms:** Lambda functions timeout during execution

**Solution:**
1. Increase timeout in Lambda configuration (up to 900 seconds):
   ```bash
   aws lambda update-function-configuration \
     --function-name ml-pipeline-metrics \
     --timeout 120
   ```

2. Check CloudWatch logs for bottlenecks:
   ```bash
   aws logs tail /aws/lambda/ml-pipeline-metrics --follow
   ```

---

### Issue 3: EventBridge Not Triggering

**Symptoms:** Pipeline doesn't execute automatically

**Solution:**
```bash
# Check EventBridge rule
aws events describe-rule --name ml-pipeline-schedule

# Check target
aws events list-targets-by-rule --rule ml-pipeline-schedule

# Enable rule if disabled
aws events enable-rule --name ml-pipeline-schedule
```

---

### Issue 4: API Gateway 404 Error

**Symptoms:** API endpoints return 404

**Solution:**
```bash
# List all API resources
aws apigateway get-resources --rest-api-id api-id

# Verify method permissions
aws apigateway get-method --rest-api-id api-id \
  --resource-id resource-id --http-method GET
```

---

### Issue 5: CloudFormation Stack Error

**Symptoms:** Stack creation fails

**Solution:**
```bash
# Get stack events
aws cloudformation describe-stack-events \
  --stack-name ml-pipeline-stack-{STUDENT_ID} \
  --query 'StackEvents[?ResourceStatus==`CREATE_FAILED`]'

# Rollback and delete
aws cloudformation delete-stack --stack-name ml-pipeline-stack-{STUDENT_ID}
```

---

## 🧹 Cleanup

### Remove AWS Resources

```bash
# Delete EventBridge rule
aws events remove-targets --rule ml-pipeline-schedule
aws events delete-rule --name ml-pipeline-schedule

# Delete Step Functions state machine
aws stepfunctions delete-state-machine \
  --state-machine-arn arn:aws:states:...

# Delete Lambda functions
aws lambda delete-function --function-name ml-pipeline-metrics
aws lambda delete-function --function-name ml-pipeline-status

# Delete API Gateway
aws apigateway delete-rest-api --rest-api-id api-id

# Delete CloudFormation stack
aws cloudformation delete-stack --stack-name ml-pipeline-stack-{STUDENT_ID}

# Empty and delete S3 bucket
aws s3 rm s3://ml-pipeline-{STUDENT_ID}-dev --recursive
aws s3 rb s3://ml-pipeline-{STUDENT_ID}-dev
```

### Cost Estimation

**Estimated monthly costs (development tier):**
- S3: ~$1-2 (small data sets)
- Lambda: ~$0.50 (minimal invocations)
- API Gateway: ~$0 (free tier for first 1M requests)
- CloudWatch: ~$0 (basic monitoring free)
- **Total:** <$5/month

---

## 📝 Next Steps

1. ✅ Run local API tests: `python infrastructure/test_api.py`
2. ✅ Deploy AWS infrastructure: `python infrastructure/deploy_aws.py`
3. ✅ Verify all endpoints are working
4. ✅ Monitor CloudWatch logs
5. ✅ Create monitoring dashboard
6. ✅ Document API responses for submission
7. ✅ Record video demonstration

---

## 🆘 Support

**For issues with deployment:**
1. Check CloudWatch logs: `aws logs tail /aws/lambda/... --follow`
2. Review infrastructure deployment log: `cat infrastructure/deployment.log`
3. Verify AWS credentials: `aws sts get-caller-identity`
4. Check AWS service status: https://status.aws.amazon.com/

---

**Generated on:** 2026-03-22  
**Version:** 1.0  
**Status:** Ready for Deployment
