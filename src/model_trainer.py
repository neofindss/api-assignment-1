"""
Model Training Module
Train and manage ML models using scikit-learn
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from typing import Tuple, Dict, Any, List
from datetime import datetime
import json
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

from .logger import setup_logger
from .utils import load_config, save_json, ensure_dir_exists


logger = setup_logger(__name__, log_file="data/metadata/model_training.log")


class ModelTrainer:
    """Model Training and Management"""
    
    def __init__(self, config_file: str = "config/ml_config.json"):
        """
        Initialize model trainer
        
        Args:
            config_file: Path to ML configuration file
        """
        self.config = load_config(config_file)
        self.models = {}
        self.model_metadata = {}
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.feature_names = None
    
    def prepare_data(
        self,
        df: pd.DataFrame,
        target_column: str = "species"
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Prepare and split data into train/test sets
        
        Args:
            df: Input DataFrame with features and target
            target_column: Name of target column
        
        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        logger.info("Preparing data for model training")
        
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found in DataFrame")
        
        # Separate features and target
        X = df.drop(columns=[target_column])
        y = df[target_column].copy()
        
        # Store feature names
        self.feature_names = list(X.columns)
        
        # Encode target if categorical (string type)
        if y.dtype == 'object':
            le = LabelEncoder()
            y = le.fit_transform(y)
            self.target_encoder = le
            logger.info(f"Encoded target classes: {le.classes_}")
        
        # Split data
        train_ratio = self.config['models']['train_test_split']
        random_state = self.config['models']['random_state']
        
        # Ensure y is numeric for stratification
        y = y.astype(int)
        
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y,
            train_size=train_ratio,
            random_state=random_state,
            stratify=y
        )
        
        logger.info(
            f"Data split: {len(self.X_train)} training, "
            f"{len(self.X_test)} test samples"
        )
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train_model(
        self,
        algorithm_name: str,
        algorithm_config: Dict[str, Any]
    ) -> Any:
        """
        Train a single model
        
        Args:
            algorithm_name: Name of the algorithm
            algorithm_config: Configuration for the algorithm
        
        Returns:
            Trained model object
        """
        if self.X_train is None:
            raise ValueError("Data not prepared. Call prepare_data() first.")
        
        logger.info(f"Training model: {algorithm_name}")
        
        start_time = datetime.utcnow()
        
        # Initialize model based on algorithm name
        if algorithm_name == "logistic_regression":
            model = LogisticRegression(**algorithm_config['hyperparameters'])
        elif algorithm_name == "random_forest":
            model = RandomForestClassifier(**algorithm_config['hyperparameters'])
        else:
            raise ValueError(f"Unknown algorithm: {algorithm_name}")
        
        # Train model
        model.fit(self.X_train, self.y_train)
        
        training_time = (datetime.utcnow() - start_time).total_seconds()
        
        self.models[algorithm_name] = model
        
        self.model_metadata[algorithm_name] = {
            "algorithm": algorithm_name,
            "trained_at": datetime.utcnow().isoformat() + "Z",
            "training_time_seconds": training_time,
            "training_samples": len(self.X_train),
            "feature_names": self.feature_names,
            "classes": list(np.unique(self.y_train))
        }
        
        logger.info(f"Model trained successfully in {training_time:.2f} seconds")
        
        return model
    
    def train_all_models(self) -> Dict[str, Any]:
        """
        Train all models defined in config
        
        Returns:
            Dictionary of trained models
        """
        logger.info("Starting training for all models")
        
        for algo_config in self.config['models']['algorithms']:
            algorithm_name = algo_config['name']
            self.train_model(algorithm_name, algo_config)
        
        logger.info(f"All {len(self.models)} models trained successfully")
        
        return self.models
    
    def save_models(self, output_dir: str = "models/") -> Dict[str, str]:
        """
        Save trained models to disk
        
        Args:
            output_dir: Directory to save models
        
        Returns:
            Dictionary of model names and file paths
        """
        ensure_dir_exists(output_dir)
        
        model_paths = {}
        
        for model_name, model in self.models.items():
            output_path = Path(output_dir) / f"{model_name}_model.joblib"
            joblib.dump(model, output_path)
            model_paths[model_name] = str(output_path)
            logger.info(f"Model saved: {output_path}")
        
        # Save metadata
        metadata_path = Path(output_dir) / "model_metadata.json"
        save_json(self.model_metadata, metadata_path)
        
        return model_paths
    
    def load_model(self, model_path: str) -> Any:
        """
        Load trained model from disk
        
        Args:
            model_path: Path to model file
        
        Returns:
            Loaded model object
        """
        model = joblib.load(model_path)
        logger.info(f"Model loaded: {model_path}")
        return model
    
    def get_feature_importance(self, model_name: str) -> Dict[str, float]:
        """
        Get feature importance for tree-based models
        
        Args:
            model_name: Name of the model
        
        Returns:
            Dictionary of feature importance scores
        """
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        
        model = self.models[model_name]
        
        if not hasattr(model, 'feature_importances_'):
            logger.warning(f"Model '{model_name}' does not have feature_importances_")
            return {}
        
        importances = model.feature_importances_
        feature_importance = {
            name: float(imp) 
            for name, imp in zip(self.feature_names, importances)
        }
        
        return dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True))


def train_ml_pipeline(
    df: pd.DataFrame,
    target_column: str = "species",
    output_dir: str = "models/",
    config_file: str = "config/ml_config.json"
) -> Tuple[Dict[str, Any], Dict[str, str]]:
    """
    Run complete ML training pipeline
    
    Args:
        df: Input DataFrame with features and target
        target_column: Name of target column
        output_dir: Output directory for models
        config_file: Configuration file path
    
    Returns:
        Tuple of (models dict, model paths dict)
    """
    ensure_dir_exists(output_dir)
    
    trainer = ModelTrainer(config_file)
    
    # Prepare data
    trainer.prepare_data(df, target_column)
    
    # Train all models
    models = trainer.train_all_models()
    
    # Save models
    model_paths = trainer.save_models(output_dir)
    
    logger.info("ML training pipeline completed successfully")
    
    return trainer.models, model_paths


if __name__ == "__main__":
    # Example usage
    df = pd.read_csv("data/processed/iris_processed.csv")
    models, paths = train_ml_pipeline(df)
    print(f"Trained models: {list(models.keys())}")
    print(f"Model paths: {paths}")
