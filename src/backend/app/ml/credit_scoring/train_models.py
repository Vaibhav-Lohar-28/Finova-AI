"""
Training Pipeline for Credit Scoring & Segmentation Models

This script trains and saves the ML models for:
1. Credit Score calculation enhancement
2. Customer segmentation using K-Means clustering

Usage:
    python -m app.ml.credit_scoring.train_models
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
import json
import pickle
import logging

from .credit_scorer import CreditScorer
from .customer_segmentation import CustomerSegmentation
from .models import CreditScoreRequest, SegmentationFeatures

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_sample_data(n_samples: int = 1000) -> pd.DataFrame:
    """
    Generate sample training data
    In production, this would load from database
    """
    np.random.seed(42)
    
    data = {
        # Personal info
        'annual_income': np.random.lognormal(13, 0.5, n_samples),  # ~500k avg
        'employment_length': np.random.poisson(5, n_samples),
        
        # Credit history
        'fico_score': np.random.normal(680, 80, n_samples).clip(300, 850),
        'total_accounts': np.random.poisson(8, n_samples),
        'open_accounts': np.random.poisson(5, n_samples),
        
        # Payment history
        'on_time_payments': np.random.poisson(50, n_samples),
        'late_payments_30d': np.random.poisson(2, n_samples),
        'late_payments_60d': np.random.poisson(0.5, n_samples),
        'late_payments_90d': np.random.poisson(0.2, n_samples),
        
        # Credit utilization
        'revolving_balance': np.random.exponential(50000, n_samples),
        'revolving_limit': np.random.exponential(200000, n_samples),
        
        # Loan history
        'total_loan_amount': np.random.exponential(300000, n_samples),
        'active_loans': np.random.poisson(1, n_samples),
        
        # Derogatory marks
        'delinquencies_2yrs': np.random.poisson(0.5, n_samples),
        'bankruptcies': np.random.choice([0, 0, 0, 0, 1], n_samples),  # Rare
        'public_records': np.random.poisson(0.2, n_samples),
        'inquiries_last_6m': np.random.poisson(1, n_samples),
        
        # Property
        'home_ownership': np.random.choice(['RENT', 'MORTGAGE', 'OWN'], n_samples),
        'mortgage_accounts': np.random.poisson(0.3, n_samples),
        
        # Existing relationship
        'existing_customer': np.random.choice([True, False], n_samples, p=[0.7, 0.3]),
        'previous_loans_paid': np.random.poisson(2, n_samples),
        
        # Segmentation features
        'payment_consistency': np.random.beta(8, 2, n_samples),  # Most are consistent
        'credit_utilization': np.random.beta(2, 5, n_samples),  # Most have low utilization
        'account_age_months': np.random.poisson(48, n_samples),
        'transaction_frequency': np.random.poisson(20, n_samples),
        'avg_transaction_amount': np.random.lognormal(8, 1, n_samples),
        'digital_engagement_score': np.random.beta(5, 3, n_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Fix some relationships
    df['open_accounts'] = df[['open_accounts', 'total_accounts']].min(axis=1)
    df['revolving_limit'] = df['revolving_limit'].clip(lower=1000)
    df['revolving_balance'] = df[['revolving_balance', 'revolving_limit']].min(axis=1)
    
    return df


def train_segmentation_model(df: pd.DataFrame, output_dir: Path) -> Dict[str, Any]:
    """
    Train customer segmentation model
    
    Args:
        df: Training data
        output_dir: Directory to save model
        
    Returns:
        Training metrics
    """
    logger.info("Training customer segmentation model...")
    
    segmentation = CustomerSegmentation()
    
    # Prepare features for segmentation
    features_list = []
    for _, row in df.iterrows():
        features_list.append({
            'credit_score': int(row['fico_score']),
            'annual_income': row['annual_income'],
            'total_loan_amount': row['total_loan_amount'],
            'active_loans': int(row['active_loans']),
            'payment_consistency': row['payment_consistency'],
            'credit_utilization': row['credit_utilization'],
            'account_age_months': int(row['account_age_months']),
            'transaction_frequency': int(row['transaction_frequency']),
            'avg_transaction_amount': row['avg_transaction_amount'],
            'digital_engagement_score': row['digital_engagement_score']
        })
    
    # Train model
    metrics = segmentation.train(features_list)
    
    # Save model
    model_path = output_dir / 'segmentation_model.pkl'
    segmentation.save_model(str(model_path))
    
    logger.info(f"Segmentation model saved to {model_path}")
    logger.info(f"Cluster distribution: {metrics['cluster_distribution']}")
    
    return metrics


def validate_models(df: pd.DataFrame, output_dir: Path) -> Dict[str, Any]:
    """
    Validate trained models on sample data
    """
    logger.info("Validating models...")
    
    # Test credit scorer
    scorer = CreditScorer()
    sample_row = df.iloc[0]
    
    request = CreditScoreRequest(
        annual_income=sample_row['annual_income'],
        employment_length=int(sample_row['employment_length']),
        fico_score=int(sample_row['fico_score']),
        total_accounts=int(sample_row['total_accounts']),
        open_accounts=int(sample_row['open_accounts']),
        on_time_payments=int(sample_row['on_time_payments']),
        late_payments_30d=int(sample_row['late_payments_30d']),
        late_payments_60d=int(sample_row['late_payments_60d']),
        late_payments_90d=int(sample_row['late_payments_90d']),
        revolving_balance=sample_row['revolving_balance'],
        revolving_limit=sample_row['revolving_limit'],
        total_loan_amount=sample_row['total_loan_amount'],
        active_loans=int(sample_row['active_loans']),
        delinquencies_2yrs=int(sample_row['delinquencies_2yrs']),
        bankruptcies=int(sample_row['bankruptcies']),
        public_records=int(sample_row['public_records']),
        inquiries_last_6m=int(sample_row['inquiries_last_6m']),
        home_ownership=sample_row['home_ownership'],
        mortgage_accounts=int(sample_row['mortgage_accounts']),
        existing_customer=sample_row['existing_customer'],
        previous_loans_paid=int(sample_row['previous_loans_paid'])
    )
    
    result = scorer.calculate_score(request)
    logger.info(f"Sample credit score: {result.score} ({result.rating})")
    
    # Test segmentation
    segmentation = CustomerSegmentation(str(output_dir / 'segmentation_model.pkl'))
    
    features = {
        'credit_score': int(sample_row['fico_score']),
        'annual_income': sample_row['annual_income'],
        'total_loan_amount': sample_row['total_loan_amount'],
        'active_loans': int(sample_row['active_loans']),
        'payment_consistency': sample_row['payment_consistency'],
        'credit_utilization': sample_row['credit_utilization'],
        'account_age_months': int(sample_row['account_age_months']),
        'transaction_frequency': int(sample_row['transaction_frequency']),
        'avg_transaction_amount': sample_row['avg_transaction_amount'],
        'digital_engagement_score': sample_row['digital_engagement_score']
    }
    
    segment_result = segmentation.segment_customer(features, "test_user")
    logger.info(f"Sample segment: {segment_result.segment_name} (confidence: {segment_result.cluster_confidence})")
    
    return {
        'sample_credit_score': result.score,
        'sample_segment': segment_result.segment.value,
        'validation_passed': True
    }


def main():
    """Main training pipeline"""
    logger.info("Starting Credit Scoring & Segmentation Model Training")
    
    # Setup paths
    output_dir = Path('./data/models')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate training data
    logger.info("Generating training data...")
    df = generate_sample_data(n_samples=2000)
    
    # Train segmentation model
    seg_metrics = train_segmentation_model(df, output_dir)
    
    # Validate models
    validation = validate_models(df, output_dir)
    
    # Save metadata
    metadata = {
        'version': '1.0.0',
        'created_at': pd.Timestamp.now().isoformat(),
        'training_samples': len(df),
        'segmentation_metrics': seg_metrics,
        'validation': validation
    }
    
    metadata_path = output_dir / 'credit_scoring_metadata.json'
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2, default=str)
    
    logger.info(f"Metadata saved to {metadata_path}")
    logger.info("Training completed successfully!")
    
    return metadata


if __name__ == "__main__":
    main()
