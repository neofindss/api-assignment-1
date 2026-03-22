"""
Utility functions for AWS interactions, config management, and data operations
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import boto3
from datetime import datetime
import hashlib


def load_config(config_file: str) -> Dict[str, Any]:
    """
    Load configuration from JSON file
    
    Args:
        config_file: Path to config JSON file
    
    Returns:
        Configuration dictionary
    """
    config_path = Path(config_file)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_file}")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    return config


def get_s3_client(region: str = "us-east-1"):
    """Get boto3 S3 client"""
    return boto3.client('s3', region_name=region)


def get_cloudwatch_client(region: str = "us-east-1"):
    """Get boto3 CloudWatch client"""
    return boto3.client('cloudwatch', region_name=region)


def upload_to_s3(
    file_path: str,
    bucket: str,
    s3_key: str,
    region: str = "us-east-1"
) -> bool:
    """
    Upload file to S3
    
    Args:
        file_path: Local file path
        bucket: S3 bucket name
        s3_key: S3 object key
        region: AWS region
    
    Returns:
        Success status
    """
    try:
        s3_client = get_s3_client(region)
        s3_client.upload_file(file_path, bucket, s3_key)
        return True
    except Exception as e:
        print(f"Error uploading to S3: {str(e)}")
        return False


def download_from_s3(
    bucket: str,
    s3_key: str,
    local_path: str,
    region: str = "us-east-1"
) -> bool:
    """
    Download file from S3
    
    Args:
        bucket: S3 bucket name
        s3_key: S3 object key
        local_path: Local file path to save
        region: AWS region
    
    Returns:
        Success status
    """
    try:
        Path(local_path).parent.mkdir(parents=True, exist_ok=True)
        s3_client = get_s3_client(region)
        s3_client.download_file(bucket, s3_key, local_path)
        return True
    except Exception as e:
        print(f"Error downloading from S3: {str(e)}")
        return False


def save_metrics_to_cloudwatch(
    metrics: Dict[str, float],
    namespace: str = "MLPipeline",
    region: str = "us-east-1"
) -> bool:
    """
    Save metrics to CloudWatch
    
    Args:
        metrics: Dictionary of metric names and values
        namespace: CloudWatch namespace
        region: AWS region
    
    Returns:
        Success status
    """
    try:
        cw_client = get_cloudwatch_client(region)
        metric_data = [
            {
                'MetricName': name,
                'Value': value,
                'Unit': 'None',
                'Timestamp': datetime.utcnow()
            }
            for name, value in metrics.items()
        ]
        
        # CloudWatch accepts max 20 metrics per request
        for i in range(0, len(metric_data), 20):
            cw_client.put_metric_data(
                Namespace=namespace,
                MetricData=metric_data[i:i+20]
            )
        
        return True
    except Exception as e:
        print(f"Error saving metrics to CloudWatch: {str(e)}")
        return False


def generate_execution_id() -> str:
    """Generate unique execution ID"""
    timestamp = datetime.utcnow().isoformat()
    hash_val = hashlib.md5(timestamp.encode()).hexdigest()[:8]
    return f"exec-{hash_val}"


def save_json(data: Any, file_path: str) -> None:
    """Save data to JSON file"""
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2, default=str)


def load_json(file_path: str) -> Any:
    """Load data from JSON file"""
    with open(file_path, 'r') as f:
        return json.load(f)


def get_project_root() -> Path:
    """Get project root directory"""
    return Path(__file__).parent.parent


def ensure_dir_exists(dir_path: str) -> None:
    """Create directory if it doesn't exist"""
    Path(dir_path).mkdir(parents=True, exist_ok=True)
