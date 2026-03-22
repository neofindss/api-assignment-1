"""
Data ETL (Extract, Transform, Load) Module
Handles data ingestion, cleaning, and preprocessing
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, Any
from sklearn.preprocessing import StandardScaler, LabelEncoder
import json
from datetime import datetime

from .logger import setup_logger
from .utils import load_config, save_json, ensure_dir_exists


logger = setup_logger(__name__, log_file="data/metadata/etl.log")


class DataETL:
    """Data ETL Pipeline"""
    
    def __init__(self, config_file: str = "config/pipeline_config.json"):
        """
        Initialize ETL pipeline
        
        Args:
            config_file: Path to pipeline configuration file
        """
        self.config = load_config(config_file)
        self.df = None
        self.df_processed = None
        self.preprocessing_metadata = {}
        self.execution_id = None
        
    def ingest_data(self, source_path: str) -> pd.DataFrame:
        """
        Ingest data from CSV file
        
        Args:
            source_path: Path to data file
        
        Returns:
            Loaded DataFrame
        """
        logger.info(f"Ingesting data from {source_path}")
        
        try:
            self.df = pd.read_csv(source_path)
            self.preprocessing_metadata["ingestion"] = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "rows": len(self.df),
                "columns": list(self.df.columns),
                "file_path": source_path
            }
            logger.info(f"Successfully loaded {len(self.df)} rows, {len(self.df.columns)} columns")
            return self.df
        except Exception as e:
            logger.error(f"Error ingesting data: {str(e)}")
            raise
    
    def analyze_data_quality(self) -> Dict[str, Any]:
        """
        Analyze data quality and generate statistics
        
        Returns:
            Dictionary with data quality metrics
        """
        if self.df is None:
            raise ValueError("No data loaded. Call ingest_data() first.")
        
        quality_report = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "total_rows": len(self.df),
            "total_columns": len(self.df.columns),
            "data_types": self.df.dtypes.astype(str).to_dict(),
            "missing_values": self.df.isnull().sum().to_dict(),
            "missing_percentage": (self.df.isnull().sum() / len(self.df) * 100).to_dict(),
            "numeric_stats": self.df.describe().to_dict(),
            "duplicates": len(self.df[self.df.duplicated()]),
        }
        
        logger.info(f"Data quality report: {len(self.df)} rows, missing values: {quality_report['missing_values']}")
        self.preprocessing_metadata["data_quality"] = quality_report
        
        return quality_report
    
    def handle_missing_values(self, strategy: str = "mean") -> pd.DataFrame:
        """
        Handle missing values in dataset
        
        Args:
            strategy: Strategy for handling missing values ('mean', 'median', 'drop')
        
        Returns:
            DataFrame with handled missing values
        """
        if self.df is None:
            raise ValueError("No data loaded. Call ingest_data() first.")
        
        logger.info(f"Handling missing values using strategy: {strategy}")
        df_copy = self.df.copy()
        
        missing_before = df_copy.isnull().sum().sum()
        
        # Handle numeric columns
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        
        if strategy == "mean":
            for col in numeric_cols:
                if df_copy[col].isnull().any():
                    df_copy[col].fillna(df_copy[col].mean(), inplace=True)
        elif strategy == "median":
            for col in numeric_cols:
                if df_copy[col].isnull().any():
                    df_copy[col].fillna(df_copy[col].median(), inplace=True)
        elif strategy == "drop":
            df_copy = df_copy.dropna()
        
        missing_after = df_copy.isnull().sum().sum()
        
        self.preprocessing_metadata["missing_values_handling"] = {
            "strategy": strategy,
            "missing_before": int(missing_before),
            "missing_after": int(missing_after),
            "rows_removed": len(self.df) - len(df_copy)
        }
        
        logger.info(f"Missing values: {missing_before} → {missing_after}")
        return df_copy
    
    def normalize_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, StandardScaler]:
        """
        Normalize numeric columns using StandardScaler
        
        Args:
            df: Input DataFrame
        
        Returns:
            Tuple of normalized DataFrame and scaler object
        """
        logger.info("Normalizing numeric columns")
        df_norm = df.copy()
        
        numeric_cols = df_norm.select_dtypes(include=[np.number]).columns
        scaler = StandardScaler()
        
        df_norm[numeric_cols] = scaler.fit_transform(df_norm[numeric_cols])
        
        self.preprocessing_metadata["normalization"] = {
            "method": "StandardScaler",
            "numeric_columns": list(numeric_cols),
            "scaler_params": {
                "mean": scaler.mean_.tolist(),
                "scale": scaler.scale_.tolist()
            }
        }
        
        logger.info(f"Normalized {len(numeric_cols)} numeric columns")
        return df_norm, scaler
    
    def encode_categorical(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Encode categorical columns using one-hot encoding
        
        Args:
            df: Input DataFrame
        
        Returns:
            Tuple of encoded DataFrame and encoding mappings
        """
        logger.info("Encoding categorical columns")
        df_encoded = df.copy()
        
        categorical_cols = df_encoded.select_dtypes(include=['object']).columns
        encoding_mappings = {}
        
        for col in categorical_cols:
            unique_values = df_encoded[col].unique()
            encoding_mappings[col] = list(unique_values)
            df_encoded[col] = pd.Categorical(df_encoded[col], categories=unique_values).codes
        
        self.preprocessing_metadata["encoding"] = {
            "method": "label_encoding",
            "categorical_columns": list(categorical_cols),
            "mappings": encoding_mappings
        }
        
        logger.info(f"Encoded {len(categorical_cols)} categorical columns")
        return df_encoded, encoding_mappings
    
    def preprocess(self) -> pd.DataFrame:
        """
        Complete preprocessing pipeline
        
        Returns:
            Preprocessed DataFrame
        """
        logger.info("Starting preprocessing pipeline")
        
        # Analyze data quality
        self.analyze_data_quality()
        
        # Handle missing values
        df_clean = self.handle_missing_values(strategy="mean")
        
        # Encode categorical columns
        df_encoded, _ = self.encode_categorical(df_clean)
        
        # Normalize numeric columns
        df_normalized, _ = self.normalize_data(df_encoded)
        
        self.df_processed = df_normalized
        
        logger.info("Preprocessing pipeline completed")
        return self.df_processed
    
    def save_preprocessed_data(self, output_path: str) -> None:
        """
        Save preprocessed data to CSV
        
        Args:
            output_path: Path to save preprocessed data
        """
        if self.df_processed is None:
            raise ValueError("No preprocessed data. Call preprocess() first.")
        
        ensure_dir_exists(str(Path(output_path).parent))
        self.df_processed.to_csv(output_path, index=False)
        
        logger.info(f"Preprocessed data saved to {output_path}")
    
    def save_metadata(self, output_path: str) -> None:
        """
        Save preprocessing metadata to JSON
        
        Args:
            output_path: Path to save metadata
        """
        ensure_dir_exists(str(Path(output_path).parent))
        save_json(self.preprocessing_metadata, output_path)
        logger.info(f"Metadata saved to {output_path}")


def run_etl_pipeline(
    input_path: str,
    output_dir: str = "data/processed/",
    config_file: str = "config/pipeline_config.json"
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Run complete ETL pipeline
    
    Args:
        input_path: Path to raw data file
        output_dir: Output directory for processed data
        config_file: Configuration file path
    
    Returns:
        Tuple of processed DataFrame and metadata dictionary
    """
    ensure_dir_exists(output_dir)
    
    etl = DataETL(config_file)
    
    # Load data
    etl.ingest_data(input_path)
    
    # Preprocess
    df_processed = etl.preprocess()
    
    # Save outputs
    output_file = Path(output_dir) / "iris_processed.csv"
    metadata_file = Path(output_dir) / "preprocessing_metadata.json"
    
    etl.save_preprocessed_data(str(output_file))
    etl.save_metadata(str(metadata_file))
    
    logger.info("ETL pipeline completed successfully")
    
    return df_processed, etl.preprocessing_metadata


if __name__ == "__main__":
    # Example usage
    try:
        df, metadata = run_etl_pipeline("data/raw/iris.csv")
        print(f"Processed data shape: {df.shape}")
        print(f"Metadata keys: {metadata.keys()}")
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}")
