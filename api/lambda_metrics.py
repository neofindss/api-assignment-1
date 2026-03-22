"""
Lambda Function: Get Model Metrics
Retrieves the latest model performance metrics
"""

import json
import boto3
import os
from datetime import datetime

s3_client = boto3.client('s3')
cw_client = boto3.client('cloudwatch')


def lambda_handler(event, context):
    """
    Lambda handler to get model metrics
    
    Event parameters:
        - model_name (optional): Specific model name, default gets best model
    
    Returns:
        JSON with model metrics
    """
    
    try:
        # Get environment variables
        bucket_name = os.environ.get('S3_BUCKET', 'ml-pipeline-bucket')
        metadata_key = os.environ.get('METADATA_KEY', 'models/model_metadata.json')
        evaluation_key = os.environ.get('EVALUATION_KEY', 'data/metadata/evaluation_report.json')
        
        # Get query parameters
        query_params = event.get('queryStringParameters', {}) or {}
        model_name = query_params.get('model_name')
        
        # Fetch evaluation report from S3
        try:
            response = s3_client.get_object(Bucket=bucket_name, Key=evaluation_key)
            evaluation_data = json.loads(response['Body'].read().decode('utf-8'))
        except:
            evaluation_data = {}
        
        # Get best model
        best_model = evaluation_data.get('best_model', 'random_forest')
        if model_name and model_name in evaluation_data.get('evaluation_results', {}):
            best_model = model_name
        
        # Extract metrics
        if best_model in evaluation_data.get('evaluation_results', {}):
            model_result = evaluation_data['evaluation_results'][best_model]
            metrics = model_result.get('metrics', {})
        else:
            metrics = {}
        
        # Fetch CloudWatch metrics
        cw_metrics = get_cloudwatch_metrics(best_model)
        
        # Prepare response
        response_body = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "best_model": best_model,
            "metrics": {
                "accuracy": round(metrics.get('accuracy', 0), 4),
                "precision": round(metrics.get('precision', 0), 4),
                "recall": round(metrics.get('recall', 0), 4),
                "f1_score": round(metrics.get('f1_score', 0), 4),
                "test_samples": metrics.get('test_samples', 0),
                "correct_predictions": metrics.get('correct_predictions', 0)
            },
            "cloudwatch_metrics": cw_metrics,
            "model_version": evaluation_data.get('timestamp', 'unknown'),
            "status": "success"
        }
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps(response_body)
        }
    
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "status": "error"
            })
        }


def get_cloudwatch_metrics(model_name):
    """Fetch metrics from CloudWatch"""
    try:
        metrics = {}
        metric_names = [
            f'Model_{model_name}_Accuracy',
            f'Model_{model_name}_Precision',
            f'Model_{model_name}_Recall',
            f'Model_{model_name}_F1Score'
        ]
        
        for metric_name in metric_names:
            try:
                response = cw_client.get_metric_statistics(
                    Namespace='MLPipeline/Models',
                    MetricName=metric_name,
                    StartTime=datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0),
                    EndTime=datetime.utcnow(),
                    Period=3600,
                    Statistics=['Average', 'Maximum']
                )
                
                if response['Datapoints']:
                    latest = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])[-1]
                    metrics[metric_name] = latest.get('Average', 0)
            except:
                pass
        
        return metrics
    except:
        return {}


if __name__ == "__main__":
    # Local testing
    event = {
        "queryStringParameters": {
            "model_name": "random_forest"
        }
    }
    context = None
    
    result = lambda_handler(event, context)
    print(json.dumps(json.loads(result['body']), indent=2))
