"""
Lambda Function: Get Pipeline Status
Retrieves the status and history of pipeline executions
"""

import json
import boto3
import os
from datetime import datetime, timedelta

s3_client = boto3.client('s3')
stepfunctions_client = boto3.client('stepfunctions')
logs_client = boto3.client('logs')


def lambda_handler(event, context):
    """
    Lambda handler to get pipeline status
    
    Event parameters:
        - limit (optional): Number of execution records to return, default 5
    
    Returns:
        JSON with pipeline execution status and data stats
    """
    
    try:
        # Get environment variables
        bucket_name = os.environ.get('S3_BUCKET', 'ml-pipeline-bucket')
        state_machine_arn = os.environ.get('STATE_MACHINE_ARN', '')
        
        # Get query parameters
        query_params = event.get('queryStringParameters', {}) or {}
        limit = int(query_params.get('limit', 5))
        
        # Fetch pipeline execution history
        pipeline_runs = get_pipeline_executions(state_machine_arn, limit)
        
        # Fetch data statistics
        data_stats = get_data_statistics(bucket_name)
        
        # Prepare response
        response_body = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "pipeline_status": "active" if pipeline_runs else "inactive",
            "last_5_runs": pipeline_runs,
            "data_statistics": data_stats,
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


def get_pipeline_executions(state_machine_arn, limit):
    """Fetch Step Functions execution history"""
    try:
        if not state_machine_arn:
            return []
        
        response = stepfunctions_client.list_executions(
            stateMachineArn=state_machine_arn,
            maxResults=limit,
            statusFilter='SUCCEEDED'  # or 'FAILED', 'RUNNING'
        )
        
        executions = []
        for execution in response.get('executions', []):
            exec_data = {
                "execution_id": execution.get('name', 'unknown'),
                "status": execution.get('status', 'unknown'),
                "start_date": execution.get('startDate').isoformat() if execution.get('startDate') else None,
                "stop_date": execution.get('stopDate').isoformat() if execution.get('stopDate') else None,
            }
            
            # Calculate duration
            if execution.get('stopDate') and execution.get('startDate'):
                duration = (execution['stopDate'] - execution['startDate']).total_seconds()
                exec_data["duration_seconds"] = round(duration, 2)
            
            # Get execution details if available
            try:
                exec_details = stepfunctions_client.describe_execution(
                    executionArn=execution.get('executionArn')
                )
                
                if exec_details.get('output'):
                    exec_data['output'] = json.loads(exec_details['output'])
            except:
                pass
            
            executions.append(exec_data)
        
        return executions
    except Exception as e:
        print(f"Error fetching executions: {str(e)}")
        return []


def get_data_statistics(bucket_name):
    """Fetch data statistics from S3"""
    try:
        stats = {
            "total_rows": 0,
            "missing_values": 0,
            "features_engineered": 0,
            "last_update": datetime.utcnow().isoformat() + "Z"
        }
        
        # Try to get metadata from S3
        try:
            response = s3_client.get_object(
                Bucket=bucket_name,
                Key='data/metadata/preprocessing_metadata.json'
            )
            metadata = json.loads(response['Body'].read().decode('utf-8'))
            
            quality_report = metadata.get('data_quality', {})
            stats['total_rows'] = quality_report.get('total_rows', 0)
            
            missing_vals = quality_report.get('missing_values', {})
            stats['missing_values'] = sum(missing_vals.values()) if isinstance(missing_vals, dict) else 0
            
            stats['features_engineered'] = quality_report.get('total_columns', 0)
        except:
            pass
        
        return stats
    except Exception as e:
        print(f"Error fetching data statistics: {str(e)}")
        return {}


if __name__ == "__main__":
    # Local testing
    event = {
        "queryStringParameters": {
            "limit": "5"
        }
    }
    context = None
    
    result = lambda_handler(event, context)
    print(json.dumps(json.loads(result['body']), indent=2))
