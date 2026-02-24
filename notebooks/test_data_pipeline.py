"""
Quick test script to verify data pipeline is working
Run this to check if data loading and processing works correctly
"""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src" / "backend"))

from app.ml.data_pipeline import DataPipeline
import pandas as pd

print("=" * 60)
print("TESTING FINOVA DATA PIPELINE")
print("=" * 60)

# Initialize pipeline
print("\n1. Initializing DataPipeline...")
pipeline = DataPipeline(data_dir="../Data")

# Test 1: Check if data file exists
print("\n2. Checking data files...")
print(f"   Accepted file exists: {pipeline.accepted_file.exists()}")
print(f"   Path: {pipeline.accepted_file}")

if not pipeline.accepted_file.exists():
    print("\nERROR: Data file not found!")
    print("   Make sure the Data folder is in the correct location.")
    sys.exit(1)

# Test 2: Load small sample
print("\n3. Loading sample data (1,000 rows)...")
try:
    df = pipeline.load_data(nrows=1000)
    print(f"Loaded {len(df)} rows")
    print(f"Columns: {df.shape[1]}")
except Exception as e:
    print(f" Error: {e}")
    sys.exit(1)

# Test 3: Create target
print("\n4. Creating target variable...")
try:
    df = pipeline.create_target_variable(df)
    print(f"  Default rate: {df['is_default'].mean():.2%}")
except Exception as e:
    print(f"   Error: {e}")
    sys.exit(1)

# Test 4: Prepare features
print("\n5. Preparing features...")
try:
    X = pipeline.prepare_features(df)
    print(f"    Features shape: {X.shape}")
    print(f"    Feature names: {list(X.columns)}")
except Exception as e:
    print(f"    Error: {e}")
    sys.exit(1)

# Test 5: Full pipeline
print("\n6. Running full pipeline (10,000 rows)...")
try:
    X, y = pipeline.process_pipeline(sample_size=10000)
    print(f"    X shape: {X.shape}")
    print(f"    y shape: {y.shape}")
    print(f"    Default rate: {y.mean():.2%}")
except Exception as e:
    print(f"    Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print(" ALL TESTS PASSED!")
print("=" * 60)
print("\nYour data pipeline is working correctly.")
print("You can now proceed to Phase 2: Model Training")
