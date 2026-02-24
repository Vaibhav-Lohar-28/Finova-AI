"""Quick model training - XGBoost compatible"""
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
import warnings
warnings.filterwarnings('ignore')

from app.ml.data_pipeline import DataPipeline

# Fix path for running from different locations
import os
os.chdir(r'D:\Finova\src\backend')

print("="*60)
print("QUICK MODEL TRAINING")
print("="*60)

# Load data
print("\n1. Loading data...")
pipeline = DataPipeline()
X, y = pipeline.process_pipeline(sample_size=30000)
print(f"   Loaded: {len(X)} samples")

# Split
print("\n2. Splitting data...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Clean infinity
print("\n3. Cleaning data...")
X_train = X_train.replace([np.inf, -np.inf], np.nan).fillna(0)
X_test = X_test.replace([np.inf, -np.inf], np.nan).fillna(0)

# Scale
print("\n4. Scaling features...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train model
print("\n5. Training XGBoost...")
scale_pos_weight = len(y_train[y_train == 0]) / len(y_train[y_train == 1])

model = xgb.XGBClassifier(
    objective='binary:logistic',
    max_depth=6,
    learning_rate=0.1,
    n_estimators=200,
    subsample=0.8,
    colsample_bytree=0.8,
    scale_pos_weight=scale_pos_weight,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train_scaled, y_train)
print("   Training complete!")

# Evaluate
print("\n6. Evaluating...")
y_pred = model.predict(X_test_scaled)
y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]

metrics = {
    'accuracy': float(accuracy_score(y_test, y_pred)),
    'precision': float(precision_score(y_test, y_pred)),
    'recall': float(recall_score(y_test, y_pred)),
    'f1_score': float(f1_score(y_test, y_pred)),
    'auc_roc': float(roc_auc_score(y_test, y_pred_proba))
}

print("\n" + "="*60)
print("RESULTS")
print("="*60)
for k, v in metrics.items():
    print(f"  {k.upper():12s}: {v:.4f} ({v:.2%})")

# Save
print("\n7. Saving model...")
model_dir = Path('../../data/models')
model_dir.mkdir(parents=True, exist_ok=True)

with open(model_dir / 'default_predictor.pkl', 'wb') as f:
    pickle.dump(model, f)

with open(model_dir / 'scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)

with open(model_dir / 'features.txt', 'w') as f:
    f.write('\n'.join(X.columns.tolist()))

metadata = {
    'model_type': 'XGBoost',
    'version': '1.0.0',
    'created_at': datetime.now().isoformat(),
    'training_samples': len(X_train),
    'features': list(X.columns),
    'metrics': metrics
}

with open(model_dir / 'default_predictor_metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)

print(f"   Model saved to: {model_dir}")
print("\n" + "="*60)
print("✅ TRAINING COMPLETE!")
print("="*60)
