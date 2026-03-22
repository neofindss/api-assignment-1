"""
Exploratory Data Analysis (EDA) Module
Generates statistics, correlations, and visualizations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, Any, List
import json
from datetime import datetime

from .logger import setup_logger
from .utils import ensure_dir_exists, save_json


logger = setup_logger(__name__, log_file="data/metadata/eda.log")


class EDAEngine:
    """Exploratory Data Analysis Engine"""
    
    def __init__(self, df: pd.DataFrame, output_dir: str = "data/metadata/"):
        """
        Initialize EDA engine
        
        Args:
            df: Input DataFrame
            output_dir: Directory for saving outputs
        """
        self.df = df.copy()
        self.output_dir = output_dir
        self.eda_report = {}
        ensure_dir_exists(output_dir)
    
    def calculate_statistics(self) -> Dict[str, Any]:
        """
        Calculate descriptive statistics
        
        Returns:
            Dictionary with statistical analysis
        """
        logger.info("Calculating descriptive statistics")
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        stats = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "describe": self.df[numeric_cols].describe().to_dict(),
            "skewness": self.df[numeric_cols].skew().to_dict(),
            "kurtosis": self.df[numeric_cols].kurtosis().to_dict(),
            "variance": self.df[numeric_cols].var().to_dict(),
        }
        
        self.eda_report["statistics"] = stats
        return stats
    
    def calculate_correlations(self) -> Dict[str, Any]:
        """
        Calculate correlation matrix
        
        Returns:
            Dictionary with correlation analysis
        """
        logger.info("Calculating correlation matrix")
        
        numeric_df = self.df.select_dtypes(include=[np.number])
        correlation_matrix = numeric_df.corr()
        
        # Find highly correlated features (threshold: 0.7)
        high_corr_pairs = []
        for i in range(len(correlation_matrix.columns)):
            for j in range(i+1, len(correlation_matrix.columns)):
                if abs(correlation_matrix.iloc[i, j]) > 0.7:
                    high_corr_pairs.append({
                        "feature1": correlation_matrix.columns[i],
                        "feature2": correlation_matrix.columns[j],
                        "correlation": float(correlation_matrix.iloc[i, j])
                    })
        
        correlation_analysis = {
            "correlation_matrix": correlation_matrix.to_dict(),
            "high_correlation_pairs": high_corr_pairs,
        }
        
        self.eda_report["correlations"] = correlation_analysis
        
        logger.info(f"Found {len(high_corr_pairs)} highly correlated feature pairs")
        return correlation_analysis
    
    def analyze_feature_importance(self) -> Dict[str, Any]:
        """
        Analyze feature importance using variance
        
        Returns:
            Dictionary with feature importance scores
        """
        logger.info("Analyzing feature importance")
        
        numeric_df = self.df.select_dtypes(include=[np.number])
        
        # Calculate variance-based importance
        variances = numeric_df.var()
        variance_importance = {
            col: float(var) for col, var in variances.items()
        }
        
        # Normalize
        total_var = sum(variance_importance.values())
        normalized_importance = {
            col: float(var / total_var * 100) 
            for col, var in variance_importance.items()
        }
        
        feature_analysis = {
            "method": "variance_based",
            "raw_variance": variance_importance,
            "normalized_importance_percentage": normalized_importance,
            "top_features": sorted(
                normalized_importance.items(),
                key=lambda x: x[1],
                reverse=True
            )[:3]
        }
        
        self.eda_report["feature_importance"] = feature_analysis
        
        logger.info(f"Top features: {[f[0] for f in feature_analysis['top_features']]}")
        return feature_analysis
    
    def generate_visualizations(self) -> Dict[str, str]:
        """
        Generate and save visualizations
        
        Returns:
            Dictionary with visualization file paths
        """
        logger.info("Generating visualizations")
        
        visualization_files = {}
        numeric_df = self.df.select_dtypes(include=[np.number])
        
        # 1. Correlation Heatmap
        try:
            plt.figure(figsize=(10, 8))
            correlation_matrix = numeric_df.corr()
            sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm')
            plt.title('Feature Correlation Matrix')
            plt.tight_layout()
            heatmap_path = Path(self.output_dir) / "correlation_heatmap.png"
            plt.savefig(heatmap_path, dpi=100)
            plt.close()
            visualization_files["correlation_heatmap"] = str(heatmap_path)
            logger.info("Saved correlation heatmap")
        except Exception as e:
            logger.error(f"Error generating heatmap: {str(e)}")
        
        # 2. Distribution plots (histograms)
        try:
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('Feature Distributions')
            
            cols = numeric_df.columns[:4]
            for idx, col in enumerate(cols):
                ax = axes[idx // 2, idx % 2]
                numeric_df[col].hist(bins=20, ax=ax, edgecolor='black')
                ax.set_title(f'{col}')
                ax.set_ylabel('Frequency')
            
            plt.tight_layout()
            dist_path = Path(self.output_dir) / "distributions.png"
            plt.savefig(dist_path, dpi=100)
            plt.close()
            visualization_files["distributions"] = str(dist_path)
            logger.info("Saved distribution plots")
        except Exception as e:
            logger.error(f"Error generating distributions: {str(e)}")
        
        # 3. Scatter plots if at least 2 numeric columns
        try:
            if len(numeric_df.columns) >= 2:
                fig, axes = plt.subplots(1, 2, figsize=(12, 5))
                fig.suptitle('Feature Relationships')
                
                # First scatter plot
                axes[0].scatter(numeric_df.iloc[:, 0], numeric_df.iloc[:, 1], alpha=0.6)
                axes[0].set_xlabel(numeric_df.columns[0])
                axes[0].set_ylabel(numeric_df.columns[1])
                axes[0].set_title('Feature 0 vs Feature 1')
                
                # Second scatter plot
                if len(numeric_df.columns) >= 3:
                    axes[1].scatter(numeric_df.iloc[:, 0], numeric_df.iloc[:, 2], alpha=0.6)
                    axes[1].set_xlabel(numeric_df.columns[0])
                    axes[1].set_ylabel(numeric_df.columns[2])
                    axes[1].set_title('Feature 0 vs Feature 2')
                
                plt.tight_layout()
                scatter_path = Path(self.output_dir) / "scatter_plots.png"
                plt.savefig(scatter_path, dpi=100)
                plt.close()
                visualization_files["scatter_plots"] = str(scatter_path)
                logger.info("Saved scatter plots")
        except Exception as e:
            logger.error(f"Error generating scatter plots: {str(e)}")
        
        # 4. Box plots
        try:
            plt.figure(figsize=(12, 6))
            numeric_df.plot(kind='box')
            plt.title('Box Plot for Numeric Features')
            plt.ylabel('Value')
            plt.tight_layout()
            box_path = Path(self.output_dir) / "box_plots.png"
            plt.savefig(box_path, dpi=100)
            plt.close()
            visualization_files["box_plots"] = str(box_path)
            logger.info("Saved box plots")
        except Exception as e:
            logger.error(f"Error generating box plots: {str(e)}")
        
        self.eda_report["visualizations"] = visualization_files
        return visualization_files
    
    def generate_report(self) -> Dict[str, Any]:
        """
        Generate complete EDA report
        
        Returns:
            Dictionary with complete EDA analysis
        """
        logger.info("Generating complete EDA report")
        
        # Run all analyses
        self.calculate_statistics()
        self.calculate_correlations()
        self.analyze_feature_importance()
        self.generate_visualizations()
        
        self.eda_report["timestamp"] = datetime.utcnow().isoformat() + "Z"
        self.eda_report["data_shape"] = list(self.df.shape)
        
        return self.eda_report
    
    def save_report(self, report_path: str) -> None:
        """
        Save EDA report to JSON
        
        Args:
            report_path: Path to save report
        """
        ensure_dir_exists(str(Path(report_path).parent))
        save_json(self.eda_report, report_path)
        logger.info(f"EDA report saved to {report_path}")


def run_eda_analysis(
    df: pd.DataFrame,
    output_dir: str = "data/metadata/"
) -> Dict[str, Any]:
    """
    Run complete EDA analysis
    
    Args:
        df: Input DataFrame
        output_dir: Output directory for reports and visualizations
    
    Returns:
        Dictionary with complete EDA report
    """
    eda_engine = EDAEngine(df, output_dir)
    report = eda_engine.generate_report()
    eda_engine.save_report(str(Path(output_dir) / "eda_report.json"))
    
    logger.info("EDA analysis completed successfully")
    return report


if __name__ == "__main__":
    # Example usage
    # Load sample data
    df = pd.read_csv("data/processed/iris_processed.csv")
    report = run_eda_analysis(df)
    print(f"EDA Report keys: {report.keys()}")
