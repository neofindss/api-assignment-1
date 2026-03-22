# AWS Deployment - Quick Start Guide

## 📦 Deployment Package Contents

This directory contains everything needed to deploy the ML Pipeline to AWS:

### Files Overview

| File | Purpose |
|------|---------|
| `deploy_aws.py` | Main deployment automation script |
| `test_api.py` | Local API endpoint testing |
| `AWS_DEPLOYMENT_GUIDE.md` | Comprehensive deployment documentation |
| `dashboard.json` | CloudWatch dashboard configuration |
| `cloudformation_template.yaml` | Infrastructure-as-Code template |
| `step_functions_definition.json` | Pipeline orchestration definition |
| `eventbridge_rule.json` | Scheduler configuration |
| `setup.sh` | Automated setup script (Linux/macOS) |
| `setup.bat` | Automated setup script (Windows) |

---

## 🚀 Quick Start (5 Minutes)

### Option A: Automated Setup (Recommended)

**Linux/macOS:**
```bash
cd infrastructure
chmod +x setup.sh
./setup.sh
```

**Windows:**
```powershell
cd infrastructure
.\setup.bat
```

### Option B: Manual Deployment

#### 1. Set Environment Variables

**PowerShell (Windows):**
```powershell
$env:STUDENT_ID = "your-student-id"
$env:AWS_REGION = "us-east-1"
```

**Bash (Linux/macOS):**
```bash
export STUDENT_ID="your-student-id"
export AWS_REGION="us-east-1"
```

#### 2. Test Local APIs

```bash
python test_api.py
```

Expected output:
- ✅ Local Metrics Endpoint: PASS
- ✅ Local Status Endpoint: PASS

#### 3. Deploy to AWS

```bash
python deploy_aws.py
```

Expected output:
```
==================================================
Starting AWS deployment...
==================================================

[Step 1] S3 Bucket: ✅ SUCCESS
[Step 2] CloudFormation Stack: ✅ SUCCESS
[Step 3] Lambda Functions: ✅ SUCCESS
[Step 4] API Gateway: ✅ SUCCESS
[Step 5] Step Functions: ✅ SUCCESS
[Step 6] EventBridge Scheduler: ✅ SUCCESS

==================================================
DEPLOYMENT SUMMARY
==================================================
✅ All deployment steps completed successfully!
```

---

## 📋 Deployment Checklist

- [ ] AWS Account set up with appropriate permissions
- [ ] AWS CLI installed and configured (`aws configure`)
- [ ] Python 3.8+ installed
- [ ] boto3 installed (`pip install boto3`)
- [ ] Student ID available
- [ ] Verify credentials: `aws sts get-caller-identity`
- [ ] Run local tests: `python test_api.py`
- [ ] Deploy AWS infrastructure: `python deploy_aws.py`
- [ ] Verify S3 bucket created
- [ ] Verify Lambda functions created
- [ ] Verify API Gateway endpoints
- [ ] Verify Step Functions state machine
- [ ] Verify EventBridge scheduler
- [ ] Test API endpoints from AWS Console
- [ ] Monitor CloudWatch logs
- [ ] Create CloudWatch dashboard

---

## 🔍 Verification Steps

### 1. Verify S3 Bucket

```bash
aws s3 ls s3://ml-pipeline-{STUDENT_ID}-dev/
```

Expected output:
```
                           PRE data/
                           PRE logs/
                           PRE models/
```

### 2. Verify Lambda Functions

```bash
aws lambda list-functions --query "Functions[?contains(FunctionName, 'ml-pipeline')]"
```

Expected output:
```
[
  {
    "FunctionName": "ml-pipeline-metrics-student123",
    "Runtime": "python3.12",
    "Handler": "lambda_metrics.lambda_handler"
  },
  {
    "FunctionName": "ml-pipeline-status-student123",
    "Runtime": "python3.12",
    "Handler": "lambda_pipeline_status.lambda_handler"
  }
]
```

### 3. Verify API Gateway

```bash
aws apigateway get-rest-apis --query "items[?contains(name, 'ml-pipeline')]"
```

Expected output:
```
[
  {
    "name": "ml-pipeline-api-student123",
    "id": "abcd1234",
    "createdDate": "2026-03-22T10:30:00Z"
  }
]
```

### 4. Verify Step Functions

```bash
aws stepfunctions list-state-machines --query "stateMachines[?contains(name, 'ml-pipeline')]"
```

Expected output:
```
[
  {
    "name": "ml-data-pipeline-student123",
    "stateMachineArn": "arn:aws:states:us-east-1:123456789:stateMachine:..."
  }
]
```

### 5. Verify EventBridge

```bash
aws events describe-rule --name ml-pipeline-schedule-{STUDENT_ID}
```

Expected output:
```
{
  "Name": "ml-pipeline-schedule-student123",
  "ScheduleExpression": "rate(3 minutes)",
  "State": "ENABLED"
}
```

---

## 🧪 Test API Endpoints

### Get Model Metrics

```bash
# Get API Gateway URL first
API_URL=$(aws apigateway get-rest-apis \
  --query "items[0].id" \
  --output text)

# Call metrics endpoint
curl -X GET "https://${API_URL}.execute-api.us-east-1.amazonaws.com/prod/api/v1/models/metrics"
```

Expected response:
```json
{
  "model": "logistic_regression",
  "accuracy": 0.9111,
  "precision": 0.9155,
  "recall": 0.9111,
  "f1_score": 0.9107,
  "timestamp": "2026-03-22T10:30:00Z"
}
```

### Get Pipeline Status

```bash
curl -X GET "https://${API_URL}.execute-api.us-east-1.amazonaws.com/prod/api/v1/pipeline/status"
```

Expected response:
```json
{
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
```

---

## 📊 Monitor Deployment

### View Deployment Logs

```bash
# Follow real-time logs during deployment
tail -f deployment.log

# View API test results
cat api_tests.log

# View Lambda execution logs
aws logs tail /aws/lambda/ml-pipeline-metrics --follow
aws logs tail /aws/lambda/ml-pipeline-status --follow
```

### Check CloudWatch Insights

```bash
# Query recent errors
aws logs start-query \
  --log-group-name '/aws/lambda/ml-pipeline-metrics' \
  --start-time $(date -d '1 hour ago' +%s) \
  --end-time $(date +%s) \
  --query-string 'fields @timestamp, @message | filter @message like /ERROR/'
```

---

## ❌ Troubleshooting

### Error: "Unable to locate credentials"

**Solution:**
```bash
# Configure AWS credentials
aws configure

# Or set environment variables
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_DEFAULT_REGION="us-east-1"
```

### Error: "Access Denied" on S3 operations

**Solution:**
```bash
# Check permissions
aws iam get-user-policy --user-name your-user \
  --policy-name s3-access

# Ensure policy includes S3 operations
```

### Error: "Lambda function timeout"

**Solution:**
```bash
# Increase timeout to 120 seconds
aws lambda update-function-configuration \
  --function-name ml-pipeline-metrics \
  --timeout 120
```

### Error: "EventBridge not triggering pipeline"

**Solution:**
```bash
# Check if rule is enabled
aws events describe-rule --name ml-pipeline-schedule-{STUDENT_ID}

# Enable if disabled
aws events enable-rule --name ml-pipeline-schedule-{STUDENT_ID}

# Check targets
aws events list-targets-by-rule --rule ml-pipeline-schedule-{STUDENT_ID}
```

---

## 📈 Expected Architecture After Deployment

```
┌─ AWS Cloud ─────────────────────────────────────────┐
│                                                     │
│  ┌─────────────────┐     ┌──────────────────┐     │
│  │ EventBridge     │────▶│ Step Functions   │     │
│  │ (3 min timer)   │     │ (Orchestrator)   │     │
│  └─────────────────┘     └──────────────────┘     │
│                               │                   │
│                   ┌───────────┴────────────┐      │
│                   ▼                        ▼      │
│            ┌──────────────┐       ┌──────────┐   │
│            │ Lambda:      │       │ Lambda:  │   │
│            │ Metrics      │       │ Status   │   │
│            └──────────────┘       └──────────┘   │
│                   │                        │      │
│                   └───────────┬────────────┘      │
│                               ▼                   │
│                        ┌──────────────┐           │
│                        │ API Gateway  │           │
│                        │ (REST API)   │           │
│                        └──────────────┘           │
│                               │                   │
│      ┌────────────────────────┼────────────────┐  │
│      ▼                        ▼                ▼  │
│   ┌─────┐            ┌──────────────┐    ┌────┐  │
│   │ S3  │            │ CloudWatch   │    │SNS │  │
│   │Bucket           │ (Monitoring) │    │Alerts  │
│   └─────┘            └──────────────┘    └────┘  │
│                                                   │
└─────────────────────────────────────────────────┘
```

---

## 📚 Additional Resources

- [AWS Deployment Guide](AWS_DEPLOYMENT_GUIDE.md) - Comprehensive documentation
- [boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [AWS CLI Reference](https://docs.aws.amazon.com/cli/latest/reference/)
- [CloudFormation User Guide](https://docs.aws.amazon.com/cloudformation/)
- [Step Functions Developer Guide](https://docs.aws.amazon.com/step-functions/)

---

## 🆘 Need Help?

1. **Check logs:**
   ```bash
   cat deployment.log
   cat api_tests.log
   aws logs tail /aws/lambda/ml-pipeline-metrics
   ```

2. **Verify AWS credentials:**
   ```bash
   aws sts get-caller-identity
   ```

3. **Review infrastructure files:**
   - `cloudformation_template.yaml` - IAM roles, permissions
   - `step_functions_definition.json` - State machine logic
   - `eventbridge_rule.json` - Scheduler configuration

4. **AWS Console:**
   - S3: Check bucket and permissions
   - Lambda: Check function code and environment variables
   - API Gateway: Test endpoints
   - CloudWatch: Check logs for errors

---

## ✅ Success Indicators

After successful deployment:
- ✅ S3 bucket contains data/models/logs folders
- ✅ 2 Lambda functions created and running
- ✅ API Gateway has /api/v1/models/metrics and /api/v1/pipeline/status endpoints
- ✅ Step Functions state machine created
- ✅ EventBridge rule active and triggering every 3 minutes
- ✅ CloudWatch logs show successful executions
- ✅ API endpoints return valid JSON responses

---

## 📝 Notes

- Initial deployment takes 5-10 minutes
- First pipeline execution may take 2-3 minutes
- EventBridge scheduler will trigger pipeline automatically every 3 minutes
- All resources will be tagged with StudentID for easy identification
- Monthly cost should be less than $5 (free tier eligible)

---

**Last Updated:** 2026-03-22  
**Version:** 1.0  
**Status:** Ready for AWS Deployment
