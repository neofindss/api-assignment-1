"""
Model Evaluation Module
Evaluate model performance and log metrics to CloudWatch
"""

import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from typing import Dict, Any, Tuple
from datetime import datetime
import json

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score
)

from .logger import setup_logger
from .utils import load_config, save_json, save_metrics_to_cloudwatch, ensure_dir_exists


logger = setup_logger(__name__, log_file="data/metadata/model_evaluation.log")


class ModelEvaluator:
    """Model Evaluation and Metrics Logging"""
    
    def __init__(self, config_file: str = "config/ml_config.json"):
        """
        Initialize model evaluator
        
        Args:
            config_file: Path to ML configuration file
        """
        self.config = load_config(config_file)
        self.evaluation_results = {}
        self.best_model = None
        self.best_model_name = None
    
    def evaluate_model(
        self,
        model: Any,
        X_test: np.ndarray,
        y_test: np.ndarray,
        model_name: str
    ) -> Dict[str, float]:
        """
        Evaluate model on test set
        
        Args:
            model: Trained model object
            X_test: Test features
            y_test: Test target
            model_name: Name of the model
        
        Returns:
            Dictionary of evaluation metrics
        """
        logger.info(f"Evaluating model: {model_name}")
        
        # Make predictions
        y_pred = model.predict(X_test)
        
        # Ensure data types are consistent
        y_test = np.asarray(y_test, dtype=int)
        y_pred = np.asarray(y_pred, dtype=int)
        
        # Calculate metrics based on config
        metrics = {}
        
        try:
            # Get unique classes
            unique_classes = np.unique(y_test)
            n_classes = len(unique_classes)
            
            metrics['accuracy'] = float(accuracy_score(y_test, y_pred))
            
            # Use appropriate averaging method based on number of classes
            if n_classes > 2:
                avg_method = 'weighted'
            else:
                avg_method = 'binary' if n_classes == 2 else 'micro'
            
            metrics['precision'] = float(precision_score(y_test, y_pred, average=avg_method, zero_division=0))
            metrics['recall'] = float(recall_score(y_test, y_pred, average=avg_method, zero_division=0))
            metrics['f1_score'] = float(f1_score(y_test, y_pred, average=avg_method, zero_division=0))
        except Exception as e:
            logger.error(f"Error calculating metrics: {str(e)}")
        
        # Additional metrics
        try:
            cm = confusion_matrix(y_test, y_pred)
            metrics['confusion_matrix'] = cm.tolist()
            
            # Classification report
            try:
                class_report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
                metrics['classification_report'] = {str(k): v for k, v in class_report.items()}
            except:
                pass
        except Exception as e:
            logger.warning(f"Could not generate confusion matrix: {str(e)}")
        
        # Prediction statistics
        metrics['predictions_distribution'] = {
            str(int(label)): int(count) 
            for label, count in zip(*np.unique(y_pred, return_counts=True))
        }
        
        metrics['test_samples'] = len(y_test)
        metrics['correct_predictions'] = int(np.sum(y_pred == y_test))
        
        self.evaluation_results[model_name] = {
            'model': model_name,
            'metrics': metrics,
            'timestamp': datetime.utcnow().isoformat() + "Z",
            'y_pred': y_pred.tolist()
        }
        
        logger.info(
            f"Model evaluation - Accuracy: {metrics['accuracy']:.4f}, "
            f"F1-Score: {metrics['f1_score']:.4f}"
        )
        
        return metrics
    
    def compare_models(self) -> Dict[str, Any]:
        """
        Compare all evaluated models
        
        Returns:
            Comparison dictionary with best model
        """
        logger.info("Comparing all models")
        
        if not self.evaluation_results:
            raise ValueError("No models evaluated yet")
        
        primary_metric = self.config['evaluation']['primary_metric']
        
        # Extract metrics for comparison
        comparison_data = {}
        for model_name, result in self.evaluation_results.items():
            comparison_data[model_name] = result['metrics'].copy()
        
        # Find best model based on primary metric
        best_model_name = max(
            comparison_data.keys(),
            key=lambda x: comparison_data[x].get(primary_metric, 0)
        )
        
        best_metrics = comparison_data[best_model_name]
        
        comparison_report = {
            'primary_metric': primary_metric,
            'timestamp': datetime.utcnow().isoformat() + "Z",
            'all_models': comparison_data,
            'best_model': best_model_name,
            'best_model_metrics': best_metrics,
            'model_comparison_table': [
                {
                    'model': name,
                    'accuracy': metrics.get('accuracy', 0),
                    'precision': metrics.get('precision', 0),
                    'recall': metrics.get('recall', 0),
                    'f1_score': metrics.get('f1_score', 0)
                }
                for name, metrics in comparison_data.items()
            ]
        }
        
        self.best_model_name = best_model_name
        
        logger.info(f"Best model: {best_model_name} ({primary_metric}: {best_metrics[primary_metric]:.4f})")
        
        return comparison_report
    
    def log_metrics_to_cloudwatch(
        self,
        model_name: str,
        metrics: Dict[str, float],
        region: str = "us-east-1"
    ) -> bool:
        """
        Log metrics to AWS CloudWatch
        
        Args:
            model_name: Name of the model
            metrics: Dictionary of metrics
            region: AWS region
        
        Returns:
            Success status
        """
        logger.info(f"Logging metrics to CloudWatch for {model_name}")
        
        cw_metrics = {
            f"Model_{model_name}_Accuracy": metrics.get('accuracy', 0) * 100,
            f"Model_{model_name}_Precision": metrics.get('precision', 0) * 100,
            f"Model_{model_name}_Recall": metrics.get('recall', 0) * 100,
            f"Model_{model_name}_F1Score": metrics.get('f1_score', 0) * 100,
        }
        
        namespace = self.config['monitoring']['cloudwatch_namespace']
        
        return save_metrics_to_cloudwatch(cw_metrics, namespace, region)
    
    def save_evaluation_report(self, output_path: str) -> None:
        """
        Save evaluation report to JSON
        
        Args:
            output_path: Path to save report
        """
        ensure_dir_exists(str(Path(output_path).parent))
        
        report = {
            'timestamp': datetime.utcnow().isoformat() + "Z",
            'evaluation_results': self.evaluation_results,
            'best_model': self.best_model_name
        }
        
        save_json(report, output_path)
        logger.info(f"Evaluation report saved to {output_path}")
    
    def generate_summary(self) -> str:
        """
        Generate text summary of evaluation results
        
        Returns:
            Summary string
        """
        if not self.evaluation_results:
            return "No models evaluated yet"
        
        summary_lines = []
        summary_lines.append("=" * 60)
        summary_lines.append("MODEL EVALUATION SUMMARY")
        summary_lines.append("=" * 60)
        
        for model_name, result in self.evaluation_results.items():
            metrics = result['metrics']
            summary_lines.append(f"\nModel: {model_name}")
            summary_lines.append("-" * 40)
            summary_lines.append(f"  Accuracy:  {metrics.get('accuracy', 0):.4f}")
            summary_lines.append(f"  Precision: {metrics.get('precision', 0):.4f}")
            summary_lines.append(f"  Recall:    {metrics.get('recall', 0):.4f}")
            summary_lines.append(f"  F1-Score:  {metrics.get('f1_score', 0):.4f}")
            summary_lines.append(f"  Test Samples: {metrics.get('test_samples', 0)}")
            summary_lines.append(f"  Correct Predictions: {metrics.get('correct_predictions', 0)}")
        
        if self.best_model_name:
            summary_lines.append(f"\n{'*' * 40}")
            summary_lines.append(f"Best Model: {self.best_model_name}")
            summary_lines.append(f"{'*' * 40}")
        
        return "\n".join(summary_lines)


def evaluate_ml_pipeline(
    models: Dict[str, Any],
    X_test: np.ndarray,
    y_test: np.ndarray,
    output_dir: str = "data/metadata/",
    config_file: str = "config/ml_config.json",
    aws_region: str = "us-east-1"
) -> Dict[str, Any]:
    """
    Run complete ML evaluation pipeline
    
    Args:
        models: Dictionary of trained models
        X_test: Test features
        y_test: Test target
        output_dir: Output directory for reports
        config_file: Configuration file path
        aws_region: AWS region for CloudWatch
    
    Returns:
        Dictionary with evaluation results
    """
    ensure_dir_exists(output_dir)
    
    evaluator = ModelEvaluator(config_file)
    
    # Evaluate each model
    for model_name, model in models.items():
        metrics = evaluator.evaluate_model(model, X_test, y_test, model_name)
        
        # Log to CloudWatch (if AWS configured)
        try:
            evaluator.log_metrics_to_cloudwatch(model_name, metrics, aws_region)
        except Exception as e:
            logger.warning(f"Could not log to CloudWatch: {str(e)}")
    
    # Compare models
    comparison = evaluator.compare_models()
    
    # Save report
    report_path = Path(output_dir) / "evaluation_report.json"
    evaluator.save_evaluation_report(str(report_path))
    
    # Print summary
    summary = evaluator.generate_summary()
    logger.info(summary)
    print(summary)
    
    logger.info("ML evaluation pipeline completed successfully")
    
    return {
        'evaluation_results': evaluator.evaluation_results,
        'comparison': comparison,
        'best_model': evaluator.best_model_name
    }


if __name__ == "__main__":
    # Example usage
    from src.model_trainer import ModelTrainer
    
    # Load data and models
    df = pd.read_csv("data/processed/iris_processed.csv")
    
    trainer = ModelTrainer()
    trainer.prepare_data(df)
    
    # Evaluate
    results = evaluate_ml_pipeline(trainer.models, trainer.X_test, trainer.y_test)
    print(f"Best model: {results['best_model']}")
