# API Documentation

## Overview

The ML Pipeline exposes two REST APIs for retrieving application details:

1. **Get Model Metrics**: Retrieve latest model performance metrics
2. **Get Pipeline Status**: Get pipeline execution status and data statistics

---

## API Endpoints

### Base URL

**Development (Local):**
```
http://localhost:3000/api
```

**Production (AWS):**
```
https://<api-gateway-id>.execute-api.us-east-1.amazonaws.com/prod/api
```

---

## Endpoint 1: Get Model Metrics

### Description
Retrieves the latest model performance metrics (accuracy, precision, recall, F1-score)

### HTTP Method
```
GET /v1/models/metrics
```

### Request

#### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| model_name | string | No | Specific model name (optional). If not provided, returns metrics for the best model. Valid values: `logistic_regression`, `random_forest` |

#### Example Request

**Without Parameters (Get Best Model):**
```bash
curl -X GET "https://api.example.com/api/v1/models/metrics"
```

**With Specific Model:**
```bash
curl -X GET "https://api.example.com/api/v1/models/metrics?model_name=random_forest"
```

### Response

#### Success Response (200)

```json
{
  "timestamp": "2026-03-22T10:30:00Z",
  "best_model": "random_forest",
  "metrics": {
    "accuracy": 0.95,
    "precision": 0.93,
    "recall": 0.94,
    "f1_score": 0.935
  },
  "test_samples": 30,
  "correct_predictions": 29,
  "model_version": "2026-03-22T09:00:00Z",
  "cloudwatch_metrics": {
    "Model_random_forest_Accuracy": 95.0,
    "Model_random_forest_Precision": 93.0
  },
  "status": "success"
}
```

#### Error Response (500)

```json
{
  "error": "S3 connection failed",
  "timestamp": "2026-03-22T10:30:05Z",
  "status": "error"
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| timestamp | string | ISO 8601 timestamp of response |
| best_model | string | Name of the best performing model |
| metrics.accuracy | float | Classification accuracy (0-1) |
| metrics.precision | float | Precision score (0-1) |
| metrics.recall | float | Recall score (0-1) |
| metrics.f1_score | float | F1 score (0-1) |
| test_samples | integer | Number of test samples |
| correct_predictions | integer | Number of correct predictions |
| model_version | string | Timestamp when model was trained |
| status | string | Response status: "success" or "error" |

### Response Status Codes

| Code | Description |
|------|-------------|
| 200 | Successful request, metrics retrieved |
| 400 | Bad request (invalid parameters) |
| 404 | Model or metrics not found |
| 500 | Internal server error |

### Use Cases

1. **Monitor Model Performance**
   - Track accuracy over time
   - Alert if accuracy drops below threshold

2. **Auto-Select Best Model**
   - Compare multiple models
   - Deploy best performing model

3. **API Dashboard**
   - Display live metrics on monitoring dashboard
   - Show model comparison

### Example Integration

**Python:**
```python
import requests
import json

def get_model_metrics(api_url, model_name=None):
    endpoint = f"{api_url}/v1/models/metrics"
    
    params = {}
    if model_name:
        params['model_name'] = model_name
    
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        metrics = response.json()
        print(f"Model: {metrics['best_model']}")
        print(f"Accuracy: {metrics['metrics']['accuracy']:.4f}")
        return metrics
    else:
        print(f"Error: {response.status_code}")
        return None

# Usage
metrics = get_model_metrics("https://api.example.com/api")
```

**JavaScript:**
```javascript
async function getModelMetrics(apiUrl, modelName = null) {
  const endpoint = `${apiUrl}/v1/models/metrics`;
  const params = modelName ? `?model_name=${modelName}` : '';
  
  try {
    const response = await fetch(`${endpoint}${params}`);
    
    if (response.ok) {
      const metrics = await response.json();
      console.log(`Model: ${metrics.best_model}`);
      console.log(`Accuracy: ${metrics.metrics.accuracy}`);
      return metrics;
    } else {
      console.error(`Error: ${response.status}`);
      return null;
    }
  } catch (error) {
    console.error(`Request failed: ${error}`);
    return null;
  }
}

// Usage
getModelMetrics('https://api.example.com/api');
```

---

## Endpoint 2: Get Pipeline Status

### Description
Retrieves the pipeline execution status, recent execution history, and data statistics

### HTTP Method
```
GET /v1/pipeline/status
```

### Request

#### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| limit | integer | No | 5 | Maximum number of execution records to return (1-100) |

#### Example Request

**Default (Last 5 Runs):**
```bash
curl -X GET "https://api.example.com/api/v1/pipeline/status"
```

**Custom Limit:**
```bash
curl -X GET "https://api.example.com/api/v1/pipeline/status?limit=10"
```

### Response

#### Success Response (200)

```json
{
  "timestamp": "2026-03-22T10:32:00Z",
  "pipeline_status": "active",
  "last_5_runs": [
    {
      "execution_id": "exec-a1b2c3d4",
      "status": "SUCCEEDED",
      "start_date": "2026-03-22T10:30:00Z",
      "stop_date": "2026-03-22T10:30:45Z",
      "duration_seconds": 45.2
    },
    {
      "execution_id": "exec-e5f6g7h8",
      "status": "SUCCEEDED",
      "start_date": "2026-03-22T10:27:00Z",
      "stop_date": "2026-03-22T10:27:42Z",
      "duration_seconds": 42.5
    }
  ],
  "data_statistics": {
    "total_rows": 1050,
    "missing_values": 12,
    "features_engineered": 15,
    "last_update": "2026-03-22T10:30:45Z"
  },
  "status": "success"
}
```

#### Error Response (500)

```json
{
  "error": "Failed to fetch Step Functions executions",
  "timestamp": "2026-03-22T10:32:05Z",
  "status": "error"
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| timestamp | string | ISO 8601 timestamp of response |
| pipeline_status | string | Current status: "active" or "inactive" |
| last_5_runs | array | Recent pipeline executions |
| last_5_runs[].execution_id | string | Unique execution identifier |
| last_5_runs[].status | string | Execution status: "SUCCEEDED", "FAILED", "RUNNING" |
| last_5_runs[].start_date | string | Execution start time (ISO 8601) |
| last_5_runs[].stop_date | string | Execution end time |
| last_5_runs[].duration_seconds | float | Total execution time in seconds |
| data_statistics.total_rows | integer | Total records processed |
| data_statistics.missing_values | integer | Missing values detected |
| data_statistics.features_engineered | integer | Total features |
| status | string | Response status: "success" or "error" |

### Response Status Codes

| Code | Description |
|------|-------------|
| 200 | Successful request, status retrieved |
| 400 | Bad request (invalid parameters) |
| 500 | Internal server error |

### Use Cases

1. **Pipeline Monitoring**
   - Track pipeline execution frequency
   - Monitor execution duration trends
   - Alert on failures

2. **Data Quality Tracking**
   - Monitor row count over time
   - Track missing values
   - Detect data anomalies

3. **Operations Dashboard**
   - Display pipeline health
   - Show execution history
   - Monitor data freshness

### Example Integration

**Python:**
```python
import requests
from datetime import datetime

def get_pipeline_status(api_url, limit=5):
    endpoint = f"{api_url}/v1/pipeline/status"
    
    params = {'limit': limit}
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        status = response.json()
        print(f"Pipeline Status: {status['pipeline_status']}")
        print(f"Total Rows: {status['data_statistics']['total_rows']}")
        
        for run in status['last_5_runs']:
            print(f"  Execution: {run['execution_id']} - {run['status']} ({run['duration_seconds']}s)")
        
        return status
    else:
        print(f"Error: {response.status_code}")
        return None

# Usage
status = get_pipeline_status("https://api.example.com/api", limit=10)
```

**JavaScript:**
```javascript
async function getPipelineStatus(apiUrl, limit = 5) {
  const endpoint = `${apiUrl}/v1/pipeline/status?limit=${limit}`;
  
  try {
    const response = await fetch(endpoint);
    
    if (response.ok) {
      const status = await response.json();
      console.log(`Pipeline Status: ${status.pipeline_status}`);
      console.log(`Total Rows: ${status.data_statistics.total_rows}`);
      
      status.last_5_runs.forEach(run => {
        console.log(`  ${run.execution_id}: ${run.status} (${run.duration_seconds}s)`);
      });
      
      return status;
    } else {
      console.error(`Error: ${response.status}`);
      return null;
    }
  } catch (error) {
    console.error(`Request failed: ${error}`);
    return null;
  }
}

// Usage
getPipelineStatus('https://api.example.com/api', 10);
```

---

## Authentication & Security

### Authentication
Currently, APIs are **publicly accessible**. For production, implement:

```bash
# Add API Key requirement
X-API-Key: your-api-key-here

# Add JWT token
Authorization: Bearer <jwt-token>

# Add AWS Signature V4
Authorization: AWS4-HMAC-SHA256 ...
```

### CORS & Rate Limiting

**CORS Headers:**
```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, OPTIONS
Access-Control-Allow-Headers: Content-Type
```

**Rate Limiting:**
- Default: 100 requests/second per IP
- Burst: 1000 requests per minute

### Best Practices

1. **Use HTTPS only** in production
2. **Implement authentication** (API Keys or OAuth2)
3. **Add request signing** (AWS Signature V4)
4. **Monitor API usage** via CloudWatch
5. **Implement circuit breakers** for resilience
6. **Cache responses** when appropriate
7. **Log all requests** for audit trails

---

## Error Handling

### Common Errors

#### 400 Bad Request
```json
{
  "error": "Invalid limit parameter (must be 1-100)",
  "status": "error"
}
```

#### 404 Not Found
```json
{
  "error": "Model 'xgboost' not found",
  "status": "error"
}
```

#### 500 Internal Server Error
```json
{
  "error": "Failed to connect to S3",
  "status": "error"
}
```

### Error Handling Code

**Python:**
```python
import requests

def safe_api_call(endpoint, params=None, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.get(endpoint, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code >= 500:
                # Retry on server errors
                time.sleep(2 ** attempt)
                continue
            else:
                # Client error
                raise Exception(f"API Error: {response.status_code}")
        
        except requests.Timeout:
            print(f"Request timeout (attempt {attempt + 1}/{max_retries})")
            continue
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    return None
```

---

## Testing APIs

### Using cURL

```bash
# Test metrics endpoint
curl -X GET "http://localhost:3000/api/v1/models/metrics"

# Test with model selection
curl -X GET "http://localhost:3000/api/v1/models/metrics?model_name=random_forest"

# Test pipeline status
curl -X GET "http://localhost:3000/api/v1/pipeline/status?limit=10"

# With verbose output
curl -v -X GET "http://localhost:3000/api/v1/models/metrics"
```

### Using Python Test Script

```bash
# Run API tests
python scripts/test_apis.py
```

### Using Postman

1. Import collection: `postman_collection.json`
2. Set {{api_url}} variable
3. Run requests in order
4. Validate responses

---

## Performance Metrics

| Metric | Target | Typical | Issues |
|--------|--------|---------|--------|
| Response Time | <500ms | 100-200ms | >1s = connection issue |
| Availability | >99% | 99.9% | <95% = config problem |
| Throughput | >1000 req/s | 5000 req/s | <100 = Lambda throttling |

---

## Monitoring & Alerts

### CloudWatch Metrics

Monitor these metrics via CloudWatch:

```
AWS/Lambda
  - Duration
  - Errors
  - Throttles
  - ConcurrentExecutions

API Gateway
  - Count
  - 4XXError
  - 5XXError
  - Latency
```

### Alert Setup

```bash
# Alert on API errors
aws cloudwatch put-metric-alarm \
  --alarm-name api-error-rate \
  --metric-name 5XXError \
  --namespace API Gateway \
  --statistic Sum \
  --threshold 5 \
  --comparison-operator GreaterThanThreshold
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-03-22 | Initial release with 2 endpoints |
| -- | -- | -- |

---

## Support

For API issues or questions, contact:
- **Email**: shreyas.rao@pilani.bits-pilani.ac.in
- **Repository Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Documentation**: See [ARCHITECTURE.md](./ARCHITECTURE.md)

---

**Last Updated**: March 22, 2026
**Status**: Production Ready
