"""
API Configuration
Settings for API Gateway and Lambda functions
"""

import json

API_CONFIG = {
    "api_name": "ml-pipeline-api",
    "stage_name": "prod",
    "endpoints": [
        {
            "path": "/models/metrics",
            "method": "GET",
            "description": "Get latest model performance metrics",
            "lambda_function": "ml-get-model-metrics",
            "query_parameters": [
                {
                    "name": "model_name",
                    "required": False,
                    "description": "Specific model name (default: best model)"
                }
            ],
            "response_example": {
                "timestamp": "2026-03-22T10:30:00Z",
                "best_model": "random_forest",
                "metrics": {
                    "accuracy": 0.95,
                    "precision": 0.93,
                    "recall": 0.94,
                    "f1_score": 0.935
                },
                "model_version": "2026-03-22T09:00:00Z",
                "status": "success"
            }
        },
        {
            "path": "/pipeline/status",
            "method": "GET",
            "description": "Get pipeline execution status and history",
            "lambda_function": "ml-get-pipeline-status",
            "query_parameters": [
                {
                    "name": "limit",
                    "required": False,
                    "description": "Number of execution records (default: 5)"
                }
            ],
            "response_example": {
                "timestamp": "2026-03-22T10:32:00Z",
                "pipeline_status": "active",
                "last_5_runs": [
                    {
                        "execution_id": "exec-12345",
                        "status": "SUCCEEDED",
                        "duration_seconds": 45,
                        "start_date": "2026-03-22T10:30:00Z",
                        "stop_date": "2026-03-22T10:30:45Z"
                    }
                ],
                "data_statistics": {
                    "total_rows": 1050,
                    "missing_values": 12,
                    "features_engineered": 15
                },
                "status": "success"
            }
        }
    ],
    "cors_allowed_origins": ["*"],
    "cors_allowed_methods": ["GET", "POST", "OPTIONS"],
    "cors_allowed_headers": ["Content-Type", "Authorization"],
    "rate_limiting": {
        "enabled": True,
        "requests_per_second": 100,
        "requests_per_day": 10000
    }
}


def get_endpoints():
    """Get list of API endpoints"""
    return API_CONFIG["endpoints"]


def get_endpoint_by_path(path):
    """Get endpoint configuration by path"""
    for endpoint in API_CONFIG["endpoints"]:
        if endpoint["path"] == path:
            return endpoint
    return None


def validate_request(path, method):
    """Validate request against API config"""
    endpoint = get_endpoint_by_path(path)
    if not endpoint:
        return False, "Endpoint not found"
    
    if endpoint["method"] != method:
        return False, f"Method {method} not allowed"
    
    return True, "Valid"


if __name__ == "__main__":
    print(json.dumps(API_CONFIG, indent=2))
