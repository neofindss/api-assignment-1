"""
Complete ML Pipeline Runner
Executes data ingestion, preprocessing, EDA, model training, and evaluation
"""

import sys
import os
from pathlib import Path
import pandas as pd
import numpy as np
import json
from datetime import datetime
import traceback

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.logger import setup_logger
from src.etl import run_etl_pipeline
from src.eda import run_eda_analysis
from src.model_trainer import train_ml_pipeline
from src.model_evaluator import evaluate_ml_pipeline
from src.utils import ensure_dir_exists, save_json, generate_execution_id


# Setup logging
logger = setup_logger(__name__, log_file="data/metadata/pipeline_execution.log")


class MLPipelineExecutor:
    """Execute complete ML pipeline"""
    
    def __init__(self):
        self.execution_id = generate_execution_id()
        self.start_time = datetime.utcnow()
        self.pipeline_log = {
            "execution_id": self.execution_id,
            "start_time": self.start_time.isoformat() + "Z",
            "stages": {}
        }
    
    def download_dataset(self):
        """Download dataset from Kaggle or local source"""
        logger.info("Stage 1: Downloading dataset")
        
        trigger_start = datetime.utcnow()
        
        # Check if dataset already exists locally
        dataset_path = Path("data/raw/iris.csv")
        
        if dataset_path.exists():
            logger.info(f"Dataset already exists at {dataset_path}")
            self.pipeline_log["stages"]["data_download"] = {
                "status": "skipped",
                "reason": "dataset_exists",
                "path": str(dataset_path),
                "duration_seconds": 0
            }
            return str(dataset_path)
        
        # Try to download from Kaggle
        try:
            ensure_dir_exists("data/raw/")
            
            # For this example, we'll use scikit-learn's iris dataset
            from sklearn.datasets import load_iris
            iris = load_iris()
            df = pd.DataFrame(
                iris.data,
                columns=['sepal_length', 'sepal_width', 'petal_length', 'petal_width']
            )
            df['species'] = iris.target
            df['species'] = df['species'].map({0: 'setosa', 1: 'versicolor', 2: 'virginica'})
            
            df.to_csv(dataset_path, index=False)
            logger.info(f"Dataset saved to {dataset_path}")
            
            trigger_end = datetime.utcnow()
            self.pipeline_log["stages"]["data_download"] = {
                "status": "success",
                "path": str(dataset_path),
                "rows": len(df),
                "columns": list(df.columns),
                "duration_seconds": (trigger_end - trigger_start).total_seconds()
            }
            
            return str(dataset_path)
        
        except Exception as e:
            logger.error(f"Error downloading dataset: {str(e)}")
            self.pipeline_log["stages"]["data_download"] = {
                "status": "failed",
                "error": str(e)
            }
            raise
    
    def run_etl(self, dataset_path):
        """Run ETL pipeline"""
        logger.info("Stage 2: Running ETL pipeline")
        
        trigger_start = datetime.utcnow()
        
        try:
            df, metadata = run_etl_pipeline(
                input_path=dataset_path,
                output_dir="data/processed/"
            )
            
            trigger_end = datetime.utcnow()
            self.pipeline_log["stages"]["etl"] = {
                "status": "success",
                "input_file": dataset_path,
                "output_shape": list(df.shape),
                "metadata": metadata.get("data_quality", {}),
                "duration_seconds": (trigger_end - trigger_start).total_seconds()
            }
            
            return df, metadata
        
        except Exception as e:
            logger.error(f"Error in ETL pipeline: {str(e)}")
            self.pipeline_log["stages"]["etl"] = {
                "status": "failed",
                "error": str(e)
            }
            raise
    
    def run_eda(self, df):
        """Run EDA analysis"""
        logger.info("Stage 3: Running EDA analysis")
        
        trigger_start = datetime.utcnow()
        
        try:
            report = run_eda_analysis(
                df=df,
                output_dir="data/metadata/"
            )
            
            trigger_end = datetime.utcnow()
            self.pipeline_log["stages"]["eda"] = {
                "status": "success",
                "visualizations": report.get("visualizations", {}),
                "duration_seconds": (trigger_end - trigger_start).total_seconds()
            }
            
            return report
        
        except Exception as e:
            logger.error(f"Error in EDA pipeline: {str(e)}")
            self.pipeline_log["stages"]["eda"] = {
                "status": "failed",
                "error": str(e)
            }
            raise
    
    def run_ml_training(self, df):
        """Run ML model training"""
        logger.info("Stage 4: Running ML model training")
        
        trigger_start = datetime.utcnow()
        
        try:
            models, model_paths = train_ml_pipeline(
                df=df,
                target_column="species",
                output_dir="models/"
            )
            
            trigger_end = datetime.utcnow()
            self.pipeline_log["stages"]["model_training"] = {
                "status": "success",
                "models_trained": list(models.keys()),
                "model_paths": model_paths,
                "duration_seconds": (trigger_end - trigger_start).total_seconds()
            }
            
            return models, model_paths
        
        except Exception as e:
            logger.error(f"Error in ML training pipeline: {str(e)}")
            self.pipeline_log["stages"]["model_training"] = {
                "status": "failed",
                "error": str(e)
            }
            raise
    
    def run_ml_evaluation(self, models, df):
        """Run ML model evaluation"""
        logger.info("Stage 5: Running ML model evaluation")
        
        trigger_start = datetime.utcnow()
        
        try:
            # Split data (same as done in trainer)
            from sklearn.model_selection import train_test_split
            
            df_copy = df.copy()
            
            # Prepare species for mapping
            if pd.api.types.is_numeric_dtype(df_copy['species']):
                # Already numeric, use as-is
                y = df_copy['species'].astype(int)
            else:
                # String format, convert to numeric
                species_map = {'setosa': 0, 'versicolor': 1, 'virginica': 2}
                y = df_copy['species'].map(species_map).astype(int)
            
            X = df_copy.drop(columns=['species'])
            
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, train_size=0.7, random_state=42, stratify=y
            )
            
            # Ensure y_test is integer type
            y_test = np.asarray(y_test, dtype=int)
            
            results = evaluate_ml_pipeline(
                models=models,
                X_test=X_test,
                y_test=y_test,
                output_dir="data/metadata/"
            )
            
            trigger_end = datetime.utcnow()
            self.pipeline_log["stages"]["model_evaluation"] = {
                "status": "success",
                "best_model": results.get("best_model"),
                "duration_seconds": (trigger_end - trigger_start).total_seconds()
            }
            
            return results
        
        except Exception as e:
            logger.error(f"Error in ML evaluation pipeline: {str(e)}")
            self.pipeline_log["stages"]["model_evaluation"] = {
                "status": "failed",
                "error": str(e)
            }
            raise
    
    def finalize(self):
        """Finalize pipeline execution"""
        end_time = datetime.utcnow()
        total_duration = (end_time - self.start_time).total_seconds()
        
        self.pipeline_log["end_time"] = end_time.isoformat() + "Z"
        self.pipeline_log["total_duration_seconds"] = total_duration
        
        # Determine overall status
        failed_stages = [
            name for name, stage in self.pipeline_log["stages"].items()
            if stage.get("status") == "failed"
        ]
        
        self.pipeline_log["overall_status"] = "failed" if failed_stages else "success"
        
        # Save log
        log_path = f"data/metadata/execution_log_{self.execution_id}.json"
        ensure_dir_exists(str(Path(log_path).parent))
        save_json(self.pipeline_log, log_path)
        
        logger.info(f"Pipeline execution log saved to {log_path}")
        
        return self.pipeline_log
    
    def print_summary(self):
        """Print execution summary"""
        print("\n" + "=" * 70)
        print("ML PIPELINE EXECUTION SUMMARY")
        print("=" * 70)
        print(f"Execution ID: {self.execution_id}")
        print(f"Start Time: {self.pipeline_log['start_time']}")
        print(f"End Time: {self.pipeline_log['end_time']}")
        print(f"Total Duration: {self.pipeline_log['total_duration_seconds']:.2f} seconds")
        print(f"Status: {self.pipeline_log['overall_status'].upper()}")
        print("\nStage Details:")
        
        for stage_name, stage_data in self.pipeline_log["stages"].items():
            status = stage_data.get("status", "unknown")
            duration = stage_data.get("duration_seconds", 0)
            print(f"  {stage_name:25} [{status:10}] {duration:.2f}s")
        
        print("=" * 70 + "\n")


def main():
    """Main execution function"""
    try:
        logger.info("Starting ML Pipeline Execution")
        
        executor = MLPipelineExecutor()
        
        # Stage 1: Download dataset
        dataset_path = executor.download_dataset()
        
        # Stage 2: ETL
        df_processed, etl_metadata = executor.run_etl(dataset_path)
        
        # Stage 3: EDA
        eda_report = executor.run_eda(df_processed)
        
        # Stage 4: Model Training
        models, model_paths = executor.run_ml_training(df_processed)
        
        # Stage 5: Model Evaluation
        eval_results = executor.run_ml_evaluation(models, df_processed)
        
        # Finalize
        executor.finalize()
        executor.print_summary()
        
        logger.info("✅ ML Pipeline Execution Completed Successfully")
        return 0
    
    except Exception as e:
        logger.error(f"❌ Pipeline execution failed: {str(e)}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
