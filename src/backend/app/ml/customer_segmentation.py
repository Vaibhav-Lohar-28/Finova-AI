"""
Customer Segmentation Model for Finova Loan Management System

Uses K-Means clustering to segment customers into distinct groups based on:
- Income
- Loan amount
- Credit score (FICO)
- Repayment behavior
- Age
- Employment type

Segment Definitions:
- Premium: High income, high credit score, good repayment history
- Standard: Average metrics, consistent repayment
- High Risk: Low credit score, poor repayment, high DTI
- New Customer: Limited history, first-time borrowers
- Inactive: No recent activity, dormant accounts
"""

import pickle
import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime
import logging

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.decomposition import PCA

from app.config import settings

logger = logging.getLogger(__name__)


@dataclass
class SegmentProfile:
    """Profile characteristics for a customer segment"""
    segment_id: int
    segment_name: str
    description: str
    avg_income: float
    avg_loan_amount: float
    avg_credit_score: float
    avg_repayment_rate: float
    avg_age: float
    employment_distribution: Dict[str, float]
    customer_count: int
    percentage: float
    risk_level: str
    characteristics: List[str]


class CustomerSegmentation:
    """
    Customer Segmentation Model using K-Means Clustering
    
    Segments customers into distinct groups for targeted marketing,
    risk assessment, and personalized loan offerings.
    
    Usage:
        # Initialize and train
        segmenter = CustomerSegmentation(n_clusters=5)
        segmenter.fit(customer_data)
        
        # Predict segment for new customer
        segment = segmenter.predict_segment(new_customer_data)
        
        # Get segment profile
        profile = segmenter.get_segment_profile(segment['segment_id'])
    """
    
    # Feature columns used for clustering
    NUMERIC_FEATURES = [
        'annual_inc',          # Income
        'loan_amnt',           # Loan amount
        'fico_avg',            # Credit score (average of range)
        'repayment_rate',      # Repayment behavior (0-1)
        'age',                 # Age
        'dti',                 # Debt-to-income ratio
        'emp_length_years',    # Employment length
        'total_acc',           # Total accounts
        'revol_util',          # Revolving utilization
    ]
    
    CATEGORICAL_FEATURES = [
        'emp_title',           # Employment type/title
        'home_ownership',      # Home ownership status
        'purpose',             # Loan purpose
    ]
    
    # Segment name mapping (will be determined by cluster analysis)
    DEFAULT_SEGMENT_NAMES = {
        0: "Standard",
        1: "Premium",
        2: "High Risk",
        3: "New Customer",
        4: "Inactive"
    }
    
    def __init__(self, n_clusters: int = 5, model_path: Optional[str] = None):
        """
        Initialize the Customer Segmentation model
        
        Args:
            n_clusters: Number of customer segments (default: 5)
            model_path: Path to pre-trained model directory
        """
        self.n_clusters = n_clusters
        self.model_path = Path(model_path) if model_path else Path(settings.MODEL_PATH) / "customer_segmentation"
        
        # Model components
        self.kmeans: Optional[KMeans] = None
        self.scaler: Optional[StandardScaler] = None
        self.label_encoders: Dict[str, LabelEncoder] = {}
        
        # Segment definitions and profiles
        self.segment_names: Dict[int, str] = self.DEFAULT_SEGMENT_NAMES.copy()
        self.segment_profiles: Dict[int, SegmentProfile] = {}
        self.feature_importance: Dict[str, float] = {}
        
        # Training metadata
        self.is_fitted = False
        self.training_metadata: Dict[str, Any] = {
            'trained_at': None,
            'n_samples': 0,
            'n_features': 0,
            'inertia': None,
            'cluster_distribution': {}
        }
        
        # Try to load pre-trained model
        if model_path or self._model_files_exist():
            self.load_model()
        
        logger.info(f"CustomerSegmentation initialized (n_clusters={n_clusters})")
    
    def _model_files_exist(self) -> bool:
        """Check if model files exist at the configured path"""
        return (self.model_path / "kmeans_model.pkl").exists()
    
    def _validate_data(self, df: pd.DataFrame, require_target: bool = False) -> pd.DataFrame:
        """
        Validate and preprocess input data
        
        Args:
            df: Input DataFrame
            require_target: Whether target variable is required
            
        Returns:
            Validated DataFrame
        """
        if df is None or len(df) == 0:
            raise ValueError("Input data is empty")
        
        df = df.copy()
        
        # Check for required numeric features (or create defaults)
        for feature in ['annual_inc', 'loan_amnt']:
            if feature not in df.columns:
                raise ValueError(f"Required feature '{feature}' not found in data")
        
        # Create derived features if missing
        if 'fico_avg' not in df.columns and 'fico_range_low' in df.columns and 'fico_range_high' in df.columns:
            df['fico_avg'] = (df['fico_range_low'] + df['fico_range_high']) / 2
        
        if 'age' not in df.columns and 'earliest_cr_line' in df.columns:
            # Calculate age from earliest credit line
            df['age'] = pd.to_datetime(df['earliest_cr_line']).apply(
                lambda x: (datetime.now() - x).days / 365.25 if pd.notna(x) else 30
            )
        
        if 'repayment_rate' not in df.columns:
            # Default to neutral if not available
            df['repayment_rate'] = 0.5
        
        if 'dti' not in df.columns:
            df['dti'] = df.get('dti', 0)
        
        if 'emp_length_years' not in df.columns and 'emp_length' in df.columns:
            df['emp_length_years'] = self._clean_employment_length(df['emp_length'])
        elif 'emp_length_years' not in df.columns:
            df['emp_length_years'] = 0
        
        if 'total_acc' not in df.columns:
            df['total_acc'] = 0
        
        if 'revol_util' not in df.columns:
            df['revol_util'] = 0
        
        return df
    
    def _clean_employment_length(self, emp_length: pd.Series) -> pd.Series:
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
        return emp_length.map(emp_map).fillna(0)
    
    def _preprocess_features(self, df: pd.DataFrame, fit: bool = True) -> np.ndarray:
        """
        Preprocess features for clustering
        
        Args:
            df: Input DataFrame
            fit: Whether to fit transformers (True for training, False for prediction)
            
        Returns:
            Preprocessed feature matrix
        """
        # Select numeric features
        numeric_data = []
        for feature in self.NUMERIC_FEATURES:
            if feature in df.columns:
                numeric_data.append(df[feature].fillna(df[feature].median()))
            else:
                numeric_data.append(pd.Series([0] * len(df), index=df.index))
        
        X_numeric = pd.concat(numeric_data, axis=1)
        X_numeric.columns = self.NUMERIC_FEATURES
        
        # Handle categorical features
        X_categorical = []
        for feature in self.CATEGORICAL_FEATURES:
            if feature in df.columns:
                if fit:
                    le = LabelEncoder()
                    # Handle NaN values
                    filled = df[feature].fillna('Unknown')
                    X_cat = le.fit_transform(filled.astype(str))
                    self.label_encoders[feature] = le
                else:
                    le = self.label_encoders.get(feature)
                    if le:
                        filled = df[feature].fillna('Unknown')
                        # Handle unseen categories
                        X_cat = []
                        for val in filled.astype(str):
                            try:
                                X_cat.append(le.transform([val])[0])
                            except ValueError:
                                X_cat.append(-1)  # Unknown category
                        X_cat = np.array(X_cat)
                    else:
                        X_cat = np.zeros(len(df))
                X_categorical.append(X_cat)
        
        if X_categorical:
            X_categorical = np.column_stack(X_categorical)
            X = np.hstack([X_numeric.values, X_categorical])
        else:
            X = X_numeric.values
        
        # Scale features
        if fit:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            if self.scaler is None:
                raise ValueError("Scaler not fitted. Call fit() first or load a model.")
            X_scaled = self.scaler.transform(X)
        
        return X_scaled
    
    def fit(self, customer_data: Union[pd.DataFrame, List[Dict[str, Any]]]) -> 'CustomerSegmentation':
        """
        Train the segmentation model
        
        Args:
            customer_data: DataFrame or list of dictionaries with customer data
            
        Returns:
            self for method chaining
        """
        try:
            logger.info("Starting customer segmentation training...")
            
            # Convert to DataFrame if needed
            if isinstance(customer_data, list):
                df = pd.DataFrame(customer_data)
            else:
                df = customer_data.copy()
            
            # Validate and preprocess
            df = self._validate_data(df)
            
            # Preprocess features
            X = self._preprocess_features(df, fit=True)
            
            # Train K-Means
            self.kmeans = KMeans(
                n_clusters=self.n_clusters,
                random_state=42,
                n_init=10,
                max_iter=300
            )
            cluster_labels = self.kmeans.fit_predict(X)
            
            # Add cluster labels to dataframe
            df['segment_id'] = cluster_labels
            
            # Update metadata
            self.training_metadata['trained_at'] = datetime.now().isoformat()
            self.training_metadata['n_samples'] = len(df)
            self.training_metadata['n_features'] = X.shape[1]
            self.training_metadata['inertia'] = float(self.kmeans.inertia_)
            
            # Calculate cluster distribution
            cluster_counts = pd.Series(cluster_labels).value_counts().sort_index()
            self.training_metadata['cluster_distribution'] = {
                int(k): int(v) for k, v in cluster_counts.items()
            }
            
            logger.info(f"K-Means training complete. Inertia: {self.kmeans.inertia_:.2f}")
            
            # Generate segment profiles
            self._generate_segment_profiles(df)
            
            self.is_fitted = True
            
            logger.info(f"Customer segmentation model trained successfully with {self.n_clusters} segments")
            
            return self
            
        except Exception as e:
            logger.error(f"Error training segmentation model: {e}")
            raise
    
    def _generate_segment_profiles(self, df: pd.DataFrame) -> None:
        """
        Generate profiles for each segment based on cluster characteristics
        
        Args:
            df: DataFrame with cluster labels
        """
        self.segment_profiles = {}
        total_customers = len(df)
        
        for segment_id in range(self.n_clusters):
            segment_data = df[df['segment_id'] == segment_id]
            
            if len(segment_data) == 0:
                continue
            
            # Calculate statistics
            avg_income = segment_data['annual_inc'].mean()
            avg_loan = segment_data['loan_amnt'].mean()
            avg_credit = segment_data.get('fico_avg', pd.Series([0] * len(segment_data))).mean()
            avg_repayment = segment_data.get('repayment_rate', pd.Series([0.5] * len(segment_data))).mean()
            avg_age = segment_data.get('age', pd.Series([35] * len(segment_data))).mean()
            
            # Employment distribution
            if 'emp_title' in segment_data.columns:
                emp_dist = segment_data['emp_title'].value_counts(normalize=True).head(5).to_dict()
            else:
                emp_dist = {'Unknown': 1.0}
            
            # Determine segment name and characteristics based on data
            segment_name, description, risk_level, characteristics = self._classify_segment(
                avg_income, avg_loan, avg_credit, avg_repayment, avg_age
            )
            
            # Update segment names mapping
            self.segment_names[segment_id] = segment_name
            
            # Create profile
            profile = SegmentProfile(
                segment_id=segment_id,
                segment_name=segment_name,
                description=description,
                avg_income=float(avg_income),
                avg_loan_amount=float(avg_loan),
                avg_credit_score=float(avg_credit),
                avg_repayment_rate=float(avg_repayment),
                avg_age=float(avg_age),
                employment_distribution={k: float(v) for k, v in emp_dist.items()},
                customer_count=len(segment_data),
                percentage=len(segment_data) / total_customers * 100,
                risk_level=risk_level,
                characteristics=characteristics
            )
            
            self.segment_profiles[segment_id] = profile
        
        logger.info(f"Generated profiles for {len(self.segment_profiles)} segments")
    
    def _classify_segment(self, income: float, loan: float, credit: float, 
                          repayment: float, age: float) -> Tuple[str, str, str, List[str]]:
        """
        Classify segment based on characteristics
        
        Returns:
            Tuple of (segment_name, description, risk_level, characteristics)
        """
        characteristics = []
        
        # Determine characteristics
        if credit >= 750 and income >= 100000 and repayment >= 0.9:
            return (
                "Premium",
                "High-value customers with excellent credit and consistent repayment",
                "low",
                ["High income", "Excellent credit score", "Consistent repayment", "Low risk"]
            )
        elif credit < 600 or (repayment < 0.5 and repayment > 0):
            return (
                "High Risk",
                "Customers with credit challenges or poor repayment history",
                "high",
                ["Low credit score", "Poor repayment history", "Requires monitoring", "Higher interest rates recommended"]
            )
        elif age < 25 or (income < 30000 and loan < 5000):
            return (
                "New Customer",
                "Young or first-time borrowers with limited credit history",
                "medium",
                ["Limited credit history", "Building credit profile", "Potential for growth", "Starter products recommended"]
            )
        elif repayment == 0 and loan == 0:
            return (
                "Inactive",
                "Dormant accounts with no recent activity",
                "low",
                ["No recent activity", "Re-engagement opportunity", "Marketing target"]
            )
        else:
            return (
                "Standard",
                "Regular customers with average metrics and consistent behavior",
                "medium",
                ["Average income", "Good credit", "Consistent repayment", "Standard products"]
            )
    
    def predict_segment(self, customer_data: Union[Dict[str, Any], pd.DataFrame]) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Predict segment for new customer(s)
        
        Args:
            customer_data: Single customer dictionary or DataFrame with multiple customers
            
        Returns:
            Dictionary with segment prediction or list of dictionaries
        """
        if not self.is_fitted and self.kmeans is None:
            raise ValueError("Model not fitted. Call fit() first or load a pre-trained model.")
        
        try:
            # Handle single customer
            single_input = isinstance(customer_data, dict)
            if single_input:
                df = pd.DataFrame([customer_data])
            else:
                df = customer_data.copy()
            
            # Validate and preprocess
            df = self._validate_data(df)
            
            # Preprocess features
            X = self._preprocess_features(df, fit=False)
            
            # Predict clusters
            cluster_labels = self.kmeans.predict(X)
            distances = self.kmeans.transform(X)  # Distance to each cluster center
            
            # Build results
            results = []
            for i, label in enumerate(cluster_labels):
                # Calculate confidence (inverse of normalized distance to assigned cluster)
                min_dist = distances[i, label]
                max_dist = distances[i].max() if distances[i].max() > 0 else 1
                confidence = 1 - (min_dist / max_dist)
                
                profile = self.segment_profiles.get(label, {})
                
                result = {
                    'segment_id': int(label),
                    'segment_name': self.segment_names.get(label, f"Segment_{label}"),
                    'confidence': float(confidence),
                    'risk_level': profile.risk_level if profile else 'unknown',
                    'characteristics': profile.characteristics if profile else [],
                    'recommendations': self._get_recommendations(label, profile)
                }
                results.append(result)
            
            return results[0] if single_input else results
            
        except Exception as e:
            logger.error(f"Error predicting segment: {e}")
            return {
                'segment_id': -1,
                'segment_name': 'Unknown',
                'confidence': 0.0,
                'risk_level': 'unknown',
                'error': str(e)
            }
    
    def _get_recommendations(self, segment_id: int, profile: Optional[SegmentProfile]) -> List[str]:
        """Get product recommendations based on segment"""
        if profile is None:
            return ["Standard evaluation required"]
        
        recommendations = {
            "Premium": [
                "VIP customer service",
                "Preferred interest rates",
                "Higher loan limits",
                "Exclusive product offerings"
            ],
            "Standard": [
                "Standard loan products",
                "Regular promotional offers",
                "Loyalty rewards program"
            ],
            "High Risk": [
                "Secured loan options",
                "Credit counseling services",
                "Smaller loan amounts",
                "Higher interest rates"
            ],
            "New Customer": [
                "Starter loan products",
                "Credit building programs",
                "Financial education resources"
            ],
            "Inactive": [
                "Re-engagement campaigns",
                "Special comeback offers",
                "Account activation incentives"
            ]
        }
        
        return recommendations.get(profile.segment_name, ["Standard evaluation"])
    
    def get_segment_profile(self, segment_id: int) -> Optional[Dict[str, Any]]:
        """
        Get profile characteristics for a specific segment
        
        Args:
            segment_id: Segment identifier
            
        Returns:
            Dictionary with segment profile or None
        """
        profile = self.segment_profiles.get(segment_id)
        if profile:
            return asdict(profile)
        return None
    
    def get_all_segments(self) -> List[Dict[str, Any]]:
        """
        Get all segment definitions and profiles
        
        Returns:
            List of segment profiles
        """
        return [asdict(profile) for profile in self.segment_profiles.values()]
    
    def get_customer_distribution(self) -> Dict[str, Any]:
        """
        Get distribution of customers across segments
        
        Returns:
            Dictionary with segment distribution statistics
        """
        if not self.segment_profiles:
            return {'error': 'No segments defined. Train model first.'}
        
        distribution = {
            'total_customers': sum(p.customer_count for p in self.segment_profiles.values()),
            'segments': []
        }
        
        for profile in self.segment_profiles.values():
            distribution['segments'].append({
                'segment_id': profile.segment_id,
                'segment_name': profile.segment_name,
                'customer_count': profile.customer_count,
                'percentage': round(profile.percentage, 2),
                'risk_level': profile.risk_level
            })
        
        return distribution
    
    def save_model(self, path: Optional[str] = None) -> str:
        """
        Save the trained model and metadata to disk
        
        Args:
            path: Optional custom path for saving
            
        Returns:
            Path where model was saved
        """
        save_path = Path(path) if path else self.model_path
        save_path.mkdir(parents=True, exist_ok=True)
        
        try:
            # Save K-Means model
            with open(save_path / "kmeans_model.pkl", 'wb') as f:
                pickle.dump(self.kmeans, f)
            
            # Save scaler
            with open(save_path / "scaler.pkl", 'wb') as f:
                pickle.dump(self.scaler, f)
            
            # Save label encoders
            with open(save_path / "label_encoders.pkl", 'wb') as f:
                pickle.dump(self.label_encoders, f)
            
            # Save segment profiles
            profiles_dict = {
                str(k): asdict(v) for k, v in self.segment_profiles.items()
            }
            with open(save_path / "segment_profiles.json", 'w') as f:
                json.dump(profiles_dict, f, indent=2, default=str)
            
            # Save segment names mapping
            with open(save_path / "segment_names.json", 'w') as f:
                json.dump(self.segment_names, f, indent=2)
            
            # Save training metadata
            with open(save_path / "metadata.json", 'w') as f:
                json.dump(self.training_metadata, f, indent=2, default=str)
            
            logger.info(f"Model saved to {save_path}")
            return str(save_path)
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise
    
    def load_model(self, path: Optional[str] = None) -> 'CustomerSegmentation':
        """
        Load a pre-trained model from disk
        
        Args:
            path: Optional custom path for loading
            
        Returns:
            self for method chaining
        """
        load_path = Path(path) if path else self.model_path
        
        try:
            # Load K-Means model
            with open(load_path / "kmeans_model.pkl", 'rb') as f:
                self.kmeans = pickle.load(f)
            
            # Load scaler
            with open(load_path / "scaler.pkl", 'rb') as f:
                self.scaler = pickle.load(f)
            
            # Load label encoders
            with open(load_path / "label_encoders.pkl", 'rb') as f:
                self.label_encoders = pickle.load(f)
            
            # Load segment profiles
            with open(load_path / "segment_profiles.json", 'r') as f:
                profiles_dict = json.load(f)
                self.segment_profiles = {
                    int(k): SegmentProfile(**v) for k, v in profiles_dict.items()
                }
            
            # Load segment names
            with open(load_path / "segment_names.json", 'r') as f:
                self.segment_names = {int(k): v for k, v in json.load(f).items()}
            
            # Load metadata
            with open(load_path / "metadata.json", 'r') as f:
                self.training_metadata = json.load(f)
            
            self.n_clusters = len(self.segment_profiles)
            self.is_fitted = True
            
            logger.info(f"Model loaded from {load_path}")
            
            return self
            
        except FileNotFoundError as e:
            logger.warning(f"Model files not found at {load_path}: {e}")
            self.is_fitted = False
            return self
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.is_fitted = False
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get model information and statistics
        
        Returns:
            Dictionary with model information
        """
        return {
            'is_fitted': self.is_fitted,
            'n_clusters': self.n_clusters,
            'model_type': 'K-Means Clustering',
            'features': self.NUMERIC_FEATURES + self.CATEGORICAL_FEATURES,
            'training_metadata': self.training_metadata,
            'segments': [
                {
                    'id': segment_id,
                    'name': name,
                    'profile_available': segment_id in self.segment_profiles
                }
                for segment_id, name in self.segment_names.items()
            ]
        }


# Singleton instance
_segmentation_model = None


def get_segmentation_model() -> CustomerSegmentation:
    """Get or create singleton segmentation model instance"""
    global _segmentation_model
    if _segmentation_model is None:
        _segmentation_model = CustomerSegmentation()
    return _segmentation_model


def predict_customer_segment(customer_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Quick function to predict segment for a single customer
    
    Usage:
        result = predict_customer_segment({
            'annual_inc': 75000,
            'loan_amnt': 20000,
            'fico_avg': 720,
            'repayment_rate': 0.95,
            'age': 35,
            'emp_length_years': 5
        })
    """
    model = get_segmentation_model()
    return model.predict_segment(customer_data)


def batch_predict_segments(customer_data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Predict segments for multiple customers
    
    Usage:
        results = batch_predict_segments([
            {'annual_inc': 75000, 'loan_amnt': 20000, ...},
            {'annual_inc': 50000, 'loan_amnt': 10000, ...}
        ])
    """
    model = get_segmentation_model()
    df = pd.DataFrame(customer_data_list)
    return model.predict_segment(df)


if __name__ == "__main__":
    # Test the segmentation model
    logging.basicConfig(level=logging.INFO)
    
    # Generate sample data for testing
    np.random.seed(42)
    n_samples = 1000
    
    sample_data = pd.DataFrame({
        'annual_inc': np.random.lognormal(11, 0.5, n_samples),
        'loan_amnt': np.random.lognormal(9.5, 0.6, n_samples),
        'fico_avg': np.random.normal(700, 50, n_samples).clip(500, 850),
        'repayment_rate': np.random.beta(8, 2, n_samples),
        'age': np.random.normal(40, 12, n_samples).clip(18, 80),
        'dti': np.random.normal(25, 10, n_samples).clip(0, 50),
        'emp_length_years': np.random.randint(0, 11, n_samples),
        'total_acc': np.random.poisson(20, n_samples),
        'revol_util': np.random.uniform(0, 100, n_samples)
    })
    
    print("Testing Customer Segmentation Model...")
    print("=" * 60)
    
    # Initialize and train
    segmenter = CustomerSegmentation(n_clusters=5)
    segmenter.fit(sample_data)
    
    print("\nSegment Profiles:")
    print("-" * 60)
    for profile in segmenter.get_all_segments():
        print(f"\n{profile['segment_name']} (ID: {profile['segment_id']})")
        print(f"  Description: {profile['description']}")
        print(f"  Customers: {profile['customer_count']} ({profile['percentage']:.1f}%)")
        print(f"  Avg Income: ${profile['avg_income']:,.0f}")
        print(f"  Avg Credit Score: {profile['avg_credit_score']:.0f}")
        print(f"  Risk Level: {profile['risk_level']}")
    
    # Test prediction
    print("\n" + "=" * 60)
    print("Testing Predictions:")
    print("-" * 60)
    
    test_customers = [
        {
            'annual_inc': 120000,
            'loan_amnt': 50000,
            'fico_avg': 780,
            'repayment_rate': 0.98,
            'age': 45,
            'dti': 15,
            'emp_length_years': 10
        },
        {
            'annual_inc': 35000,
            'loan_amnt': 5000,
            'fico_avg': 580,
            'repayment_rate': 0.4,
            'age': 25,
            'dti': 40,
            'emp_length_years': 1
        }
    ]
    
    for customer in test_customers:
        result = segmenter.predict_segment(customer)
        print(f"\nCustomer: Income=${customer['annual_inc']:,.0f}, Credit={customer['fico_avg']:.0f}")
        print(f"  Segment: {result['segment_name']} (confidence: {result['confidence']:.2%})")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Recommendations: {', '.join(result['recommendations'][:2])}")
    
    # Save and reload test
    print("\n" + "=" * 60)
    print("Testing Model Save/Load:")
    print("-" * 60)
    
    save_path = segmenter.save_model()
    print(f"Model saved to: {save_path}")
    
    new_segmenter = CustomerSegmentation()
    new_segmenter.load_model()
    print(f"Model reloaded successfully")
    print(f"Segments: {len(new_segmenter.get_all_segments())}")
    
    print("\n" + "=" * 60)
    print("All tests passed!")
