"""
Finova Data Pipeline Module
Handles data loading, cleaning, and preprocessing for ML models
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class DataPipeline:
    """
    Data Pipeline for Loan Default Prediction
    
    Handles:
    - Data loading from CSV files
    - Data cleaning and preprocessing
    - Feature engineering
    - Train/test splitting
    """
    
    def __init__(self, data_dir: str = "../../Data"):
        """
        Initialize the data pipeline
        
        Args:
            data_dir: Path to data directory
        """
        self.data_dir = Path(data_dir)
        self.accepted_file = self.data_dir / "accepted_2007_to_2018Q4.csv"
        self.rejected_file = self.data_dir / "rejected_2007_to_2018Q4.csv"
        
        # Define column mappings
        self.target_col = 'loan_status'
        self.id_col = 'id'
        
        logger.info(f"DataPipeline initialized with data_dir: {self.data_dir.absolute()}")
    
    def load_data(self, nrows: Optional[int] = None, usecols: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Load accepted loans data
        
        Args:
            nrows: Number of rows to load (None for all)
            usecols: List of columns to load (None for all)
            
        Returns:
            DataFrame with loan data
        """
        logger.info(f"Loading data from {self.accepted_file}")
        
        if not self.accepted_file.exists():
            raise FileNotFoundError(f"Data file not found: {self.accepted_file}")
        
        df = pd.read_csv(self.accepted_file, nrows=nrows, usecols=usecols, low_memory=False)
        
        logger.info(f"Loaded {len(df):,} rows with {df.shape[1]} columns")
        return df
    
    def create_target_variable(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create binary target variable for default prediction
        
        Default statuses: Charged Off, Default, Late (31-120 days)
        Good statuses: Fully Paid, Current
        """
        default_statuses = [
            'Charged Off', 
            'Default', 
            'Late (31-120 days)',
            'Late (16-30 days)',
            'Does not meet the credit policy. Status:Charged Off'
        ]
        
        df['is_default'] = df['loan_status'].isin(default_statuses).astype(int)
        
        # Remove loans that are still active (Current, In Grace Period)
        active_statuses = ['Current', 'In Grace Period', 'Late (1-15 days)']
        df = df[~df['loan_status'].isin(active_statuses)].copy()
        
        logger.info(f"Target variable created. Default rate: {df['is_default'].mean():.2%}")
        logger.info(f"Removed active loans. Remaining: {len(df):,} rows")
        
        return df
    
    def clean_interest_rate(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean interest rate column (remove % and convert to float)"""
        if df['int_rate'].dtype == object:
            df['int_rate'] = df['int_rate'].str.replace('%', '').astype(float)
        return df
    
    def clean_revolve_util(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean revolving utilization column"""
        if 'revol_util' in df.columns:
            if df['revol_util'].dtype == object:
                df['revol_util'] = df['revol_util'].str.replace('%', '')
            df['revol_util'] = pd.to_numeric(df['revol_util'], errors='coerce')
        return df
    
    def clean_employment_length(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert employment length to numeric"""
        emp_map = {
            '< 1 year': 0,
            '1 year': 1,
            '2 years': 2,
            '3 years': 3,
            '4 years': 4,
            '5 years': 5,
            '6 years': 6,
            '7 years': 7,
            '8 years': 8,
            '9 years': 9,
            '10+ years': 10,
            'n/a': np.nan
        }
        
        if 'emp_length' in df.columns:
            df['emp_length_years'] = df['emp_length'].map(emp_map)
        
        return df
    
    def clean_grade(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert grade to numeric"""
        grade_map = {'A': 7, 'B': 6, 'C': 5, 'D': 4, 'E': 3, 'F': 2, 'G': 1}
        
        if 'grade' in df.columns:
            df['grade_num'] = df['grade'].map(grade_map)
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame, numeric_cols: List[str]) -> pd.DataFrame:
        """Handle missing values in numeric columns"""
        for col in numeric_cols:
            if col in df.columns:
                # Fill with median for numeric columns
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
                # Replace infinity with large finite values
                df[col] = df[col].replace([np.inf, -np.inf], [1e10, -1e10])
                
                logger.debug(f"Filled {col} missing values with median: {median_val}")
        
        return df
    
    def remove_outliers(self, df: pd.DataFrame, columns: List[str], 
                        lower_percentile: float = 0.01,
                        upper_percentile: float = 0.99) -> pd.DataFrame:
        """Remove extreme outliers"""
        initial_rows = len(df)
        
        for col in columns:
            if col in df.columns:
                lower = df[col].quantile(lower_percentile)
                upper = df[col].quantile(upper_percentile)
                df = df[(df[col] >= lower) & (df[col] <= upper)]
        
        removed = initial_rows - len(df)
        logger.info(f"Removed {removed:,} outliers ({removed/initial_rows:.2%})")
        
        return df
    
    def get_feature_columns(self) -> List[str]:
        """Get list of feature columns for ML"""
        return [
            'loan_amnt',
            'term_months',
            'int_rate',
            'installment',
            'annual_inc',
            'dti',
            'fico_avg',
            'loan_to_income',
            'delinq_2yrs',
            'open_acc',
            'pub_rec',
            'revol_bal',
            'revol_util',
            'total_acc',
            'emp_length_years',
            'grade_num',
            'mort_acc',
            'pub_rec_bankruptcies'
        ]
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for ML model
        
        Args:
            df: Raw dataframe
            
        Returns:
            DataFrame with engineered features
        """
        logger.info("Preparing features...")
        
        # Create copy to avoid modifying original
        df = df.copy()
        
        # Clean individual columns
        df = self.clean_interest_rate(df)
        df = self.clean_revolve_util(df)
        df = self.clean_employment_length(df)
        df = self.clean_grade(df)
        
        # Create new features
        df['fico_avg'] = (df['fico_range_low'] + df['fico_range_high']) / 2
        df['loan_to_income'] = df['loan_amnt'] / df['annual_inc']
        df['term_months'] = df['term'].str.extract('(\d+)').astype(float)
        
        # Select only required features
        feature_cols = self.get_feature_columns()
        
        # Ensure all columns exist
        available_cols = [col for col in feature_cols if col in df.columns]
        missing_cols = set(feature_cols) - set(available_cols)
        
        if missing_cols:
            logger.warning(f"Missing columns: {missing_cols}")
        
        # Handle missing values
        df = self.handle_missing_values(df, available_cols)
        
        logger.info(f"Feature preparation complete. Features: {len(available_cols)}")
        
        return df[available_cols]
    
    def process_pipeline(self, sample_size: Optional[int] = 500000) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Complete data processing pipeline
        
        Args:
            sample_size: Number of rows to process (None for all)
            
        Returns:
            Tuple of (X, y) ready for ML
        """
        logger.info("=" * 60)
        logger.info("STARTING DATA PIPELINE")
        logger.info("=" * 60)
        
        # 1. Load data
        df = self.load_data(nrows=sample_size)
        
        # 2. Create target
        df = self.create_target_variable(df)
        
        # 3. Prepare features
        X = self.prepare_features(df)
        
        # 4. Get target
        y = df['is_default']
        
        # 5. Remove rows with NaN in features
        mask = X.notna().all(axis=1)
        X = X[mask]
        y = y[mask]
        
        logger.info("=" * 60)
        logger.info(f"PIPELINE COMPLETE")
        logger.info(f"Final dataset: {len(X):,} rows, {X.shape[1]} features")
        logger.info(f"Default rate: {y.mean():.2%}")
        logger.info("=" * 60)
        
        return X, y


# Convenience function for quick usage
def get_training_data(sample_size: int = 500000) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Quick function to get processed training data
    
    Usage:
        X, y = get_training_data(sample_size=100000)
    """
    pipeline = DataPipeline()
    return pipeline.process_pipeline(sample_size=sample_size)


if __name__ == "__main__":
    # Test the pipeline
    logging.basicConfig(level=logging.INFO)
    
    print("Testing data pipeline...")
    X, y = get_training_data(sample_size=10000)
    
    print(f"\nFeatures shape: {X.shape}")
    print(f"Target shape: {y.shape}")
    print(f"\nFeature columns: {list(X.columns)}")
    print(f"\nFirst 5 rows:")
    print(X.head())
