"""
ML Pipeline Package
Cloud-native data science and machine learning application
"""

__version__ = "1.0.0"
__author__ = "ML Pipeline Team"

from .logger import setup_logger
from .utils import load_config, upload_to_s3, download_from_s3
from .etl import DataETL, run_etl_pipeline
from .eda import EDAEngine, run_eda_analysis
from .model_trainer import ModelTrainer, train_ml_pipeline
from .model_evaluator import ModelEvaluator, evaluate_ml_pipeline

__all__ = [
    'setup_logger',
    'load_config',
    'upload_to_s3',
    'download_from_s3',
    'DataETL',
    'run_etl_pipeline',
    'EDAEngine',
    'run_eda_analysis',
    'ModelTrainer',
    'train_ml_pipeline',
    'ModelEvaluator',
    'evaluate_ml_pipeline',
]
