"""
Default Prediction Model Training Script
Train and save XGBoost model for loan default prediction
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pandas as pd
import numpy as np
import pickle
import json
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import xgboost as xgb

from app.ml.data_pipeline import DataPipeline
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def train_default_prediction_model(sample_size: int = 100000, save_model: bool = True):
    """
    Train XGBoost model for loan default prediction
    
    Args:
        sample_size: Number of samples to use for training
        save_model: Whether to save the model to disk
        
    Returns:
        dict: Training metrics and model paths
    """
    logger.info("=" * 60)
    logger.info("STARTING MODEL TRAINING")
    logger.info("=" * 60)
    
    # 1. Load data
    logger.info(f"Loading {sample_size:,} samples...")
    pipeline = DataPipeline()
    X, y = pipeline.process_pipeline(sample_size=sample_size)
    logger.info(f"Data loaded: {X.shape[0]:,} samples, {X.shape[1]} features")
    logger.info(f"Default rate: {y.mean():.2%}")
    
    # 2. Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    logger.info(f"Train set: {len(X_train):,}, Test set: {len(X_test):,}")
    
    # 3. Clean infinity values
    logger.info("Cleaning data...")
    X_train = X_train.replace([np.inf, -np.inf], np.nan).fillna(0)
    X_test = X_test.replace([np.inf, -np.inf], np.nan).fillna(0)
    
    # 4. Scale features
    logger.info("Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # 4. Calculate scale_pos_weight for imbalanced data
    scale_pos_weight = len(y_train[y_train == 0]) / len(y_train[y_train == 1])
    logger.info(f"Scale pos weight: {scale_pos_weight:.2f}")
    
    # 5. XGBoost parameters
    xgb_params = {
        'objective': 'binary:logistic',
        'eval_metric': ['auc', 'logloss'],
        'max_depth': 8,
        'learning_rate': 0.05,
        'n_estimators': 500,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'scale_pos_weight': scale_pos_weight,
        'reg_alpha': 0.1,
        'reg_lambda': 1.0,
        'min_child_weight': 3,
        'gamma': 0.1,
        'random_state': 42,
        'n_jobs': -1,
        'tree_method': 'hist',
    }
    
    # 6. Train model
    logger.info("Training XGBoost model...")
    model = xgb.XGBClassifier(**xgb_params)
    
    model.fit(
        X_train_scaled, y_train,
        eval_set=[(X_test_scaled, y_test)],
        early_stopping_rounds=50,
        verbose=100
    )
    logger.info(f"Training complete! Best iteration: {model.best_iteration}")
    
    # 7. Evaluate
    logger.info("Evaluating model...")
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    metrics = {
        'accuracy': float(accuracy_score(y_test, y_pred)),
        'precision': float(precision_score(y_test, y_pred)),
        'recall': float(recall_score(y_test, y_pred)),
        'f1_score': float(f1_score(y_test, y_pred)),
        'auc_roc': float(roc_auc_score(y_test, y_pred_proba))
    }
    
    logger.info("=" * 60)
    logger.info("MODEL PERFORMANCE")
    logger.info("=" * 60)
    for metric, value in metrics.items():
        logger.info(f"  {metric.upper():12s}: {value:.4f} ({value:.2%})")
    
    # 8. Save model
    if save_model:
        logger.info("Saving model...")
        model_dir = Path(settings.MODEL_PATH)
        model_dir.mkdir(parents=True, exist_ok=True)
        
        # Save model
        model_path = model_dir / 'default_predictor.pkl'
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        # Save scaler
        scaler_path = model_dir / 'scaler.pkl'
        with open(scaler_path, 'wb') as f:
            pickle.dump(scaler, f)
        
        # Save feature list
        features_path = model_dir / 'features.txt'
        with open(features_path, 'w') as f:
            f.write('\n'.join(X.columns.tolist()))
        
        # Save metadata
        metadata = {
            'model_type': 'XGBoost',
            'version': '1.0.0',
            'created_at': datetime.now().isoformat(),
            'training_samples': len(X_train),
            'features': list(X.columns),
            'metrics': metrics,
            'hyperparameters': xgb_params
        }
        metadata_path = model_dir / 'default_predictor_metadata.json'
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Model saved to: {model_dir}")
        
        return {
            'model': model,
            'scaler': scaler,
            'metrics': metrics,
            'model_path': str(model_path),
            'scaler_path': str(scaler_path)
        }
    
    return {'model': model, 'scaler': scaler, 'metrics': metrics}


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train default prediction model')
    parser.add_argument('--samples', type=int, default=100000, help='Number of samples')
    parser.add_argument('--no-save', action='store_true', help='Do not save model')
    args = parser.parse_args()
    
    result = train_default_prediction_model(
        sample_size=args.samples,
        save_model=not args.no_save
    )
    
    print("\n" + "=" * 60)
    print("TRAINING COMPLETE!")
    print("=" * 60)
