"""
Customer Segmentation System

Uses K-Means clustering to segment customers into distinct groups:
- VIP: High value, excellent credit
- Premium: Good value, good credit
- Standard: Average customers
- Growing: New/potential growth customers
- High Risk: Need monitoring
- At Risk: Financial distress signals
"""
import pickle
import numpy as np
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import logging

from .models import (
    CustomerSegment, CustomerSegmentationResult, 
    SegmentProfile, SegmentationFeatures
)

logger = logging.getLogger(__name__)


class CustomerSegmentation:
    """
    Customer Segmentation using K-Means Clustering
    
    Segments customers based on:
    - Credit score
    - Income level
    - Loan behavior
    - Payment patterns
    - Engagement metrics
    """
    
    # Number of clusters
    N_CLUSTERS = 6
    
    # Segment definitions (will be mapped to clusters after training)
    SEGMENT_PROFILES = {
        CustomerSegment.VIP: SegmentProfile(
            segment=CustomerSegment.VIP,
            name="VIP Customers",
            description="Highest value customers with excellent credit",
            avg_credit_score=780,
            avg_income=2500000,
            avg_loan_amount=2000000,
            default_rate=0.01,
            max_loan_multiplier=10.0,
            interest_rate_range=(8.5, 11.0),
            recommended_products=["Premium Personal Loan", "Business Loan", "Home Loan"],
            marketing_strategy="White glove service, exclusive offers, relationship manager"
        ),
        CustomerSegment.PREMIUM: SegmentProfile(
            segment=CustomerSegment.PREMIUM,
            name="Premium Customers",
            description="High value customers with good credit",
            avg_credit_score=720,
            avg_income=1200000,
            avg_loan_amount=800000,
            default_rate=0.03,
            max_loan_multiplier=8.0,
            interest_rate_range=(9.5, 12.5),
            recommended_products=["Personal Loan", "Car Loan", "Credit Card"],
            marketing_strategy="Priority service, personalized offers"
        ),
        CustomerSegment.STANDARD: SegmentProfile(
            segment=CustomerSegment.STANDARD,
            name="Standard Customers",
            description="Average customers with stable profiles",
            avg_credit_score=680,
            avg_income=600000,
            avg_loan_amount=300000,
            default_rate=0.08,
            max_loan_multiplier=5.0,
            interest_rate_range=(11.0, 14.0),
            recommended_products=["Personal Loan", "Two-wheeler Loan"],
            marketing_strategy="Standard service, seasonal campaigns"
        ),
        CustomerSegment.GROWING: SegmentProfile(
            segment=CustomerSegment.GROWING,
            name="Growing Customers",
            description="New customers or those with growth potential",
            avg_credit_score=650,
            avg_income=400000,
            avg_loan_amount=150000,
            default_rate=0.12,
            max_loan_multiplier=4.0,
            interest_rate_range=(12.0, 15.0),
            recommended_products=["Starter Loan", "Credit Builder Loan"],
            marketing_strategy="Onboarding focus, educational content"
        ),
        CustomerSegment.HIGH_RISK: SegmentProfile(
            segment=CustomerSegment.HIGH_RISK,
            name="High Risk Customers",
            description="Customers requiring extra monitoring",
            avg_credit_score=580,
            avg_income=500000,
            avg_loan_amount=200000,
            default_rate=0.25,
            max_loan_multiplier=3.0,
            interest_rate_range=(14.0, 18.0),
            recommended_products=["Secured Loan", "Gold Loan"],
            marketing_strategy="Risk-based pricing, close monitoring"
        ),
        CustomerSegment.AT_RISK: SegmentProfile(
            segment=CustomerSegment.AT_RISK,
            name="At Risk Customers",
            description="Showing signs of financial stress",
            avg_credit_score=550,
            avg_income=450000,
            avg_loan_amount=100000,
            default_rate=0.35,
            max_loan_multiplier=2.0,
            interest_rate_range=(16.0, 20.0),
            recommended_products=["Debt Consolidation", "Restructuring"],
            marketing_strategy="Retention focus, workout solutions"
        )
    }
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path
        self.model: Optional[KMeans] = None
        self.scaler: Optional[StandardScaler] = None
        self.is_trained = False
        self.cluster_to_segment: Dict[int, CustomerSegment] = {}
        self.version = "1.0.0"
        
        if model_path:
            self._load_model()
    
    def _load_model(self) -> None:
        """Load trained model and scaler"""
        try:
            if self.model_path and Path(self.model_path).exists():
                with open(self.model_path, 'rb') as f:
                    saved_data = pickle.load(f)
                    self.model = saved_data.get('model')
                    self.scaler = saved_data.get('scaler')
                    self.cluster_to_segment = saved_data.get('cluster_map', {})
                self.is_trained = True
                logger.info(f"Segmentation model loaded from {self.model_path}")
        except Exception as e:
            logger.warning(f"Could not load segmentation model: {e}")
            self.is_trained = False
    
    def save_model(self, path: str) -> None:
        """Save trained model and scaler"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        saved_data = {
            'model': self.model,
            'scaler': self.scaler,
            'cluster_map': self.cluster_to_segment,
            'version': self.version,
            'created_at': datetime.utcnow().isoformat()
        }
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(saved_data, f)
        logger.info(f"Segmentation model saved to {path}")
    
    def train(self, features_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Train the segmentation model
        
        Args:
            features_list: List of customer feature dictionaries
            
        Returns:
            Training metrics and cluster info
        """
        if len(features_list) < self.N_CLUSTERS * 10:
            raise ValueError(f"Need at least {self.N_CLUSTERS * 10} samples for training")
        
        # Prepare features
        X = self._prepare_features(features_list)
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Train K-Means
        self.model = KMeans(
            n_clusters=self.N_CLUSTERS,
            random_state=42,
            n_init=10,
            max_iter=300
        )
        labels = self.model.fit_predict(X_scaled)
        
        # Map clusters to segments
        self._map_clusters_to_segments(X, labels)
        
        self.is_trained = True
        
        # Calculate metrics
        inertia = self.model.inertia_
        cluster_counts = np.bincount(labels)
        
        return {
            'inertia': float(inertia),
            'n_samples': len(features_list),
            'n_clusters': self.N_CLUSTERS,
            'cluster_distribution': {
                self.cluster_to_segment.get(i, f'cluster_{i}'): int(count)
                for i, count in enumerate(cluster_counts)
            },
            'cluster_centers': self.model.cluster_centers_.tolist()
        }
    
    def _prepare_features(self, features_list: List[Dict[str, Any]]) -> np.ndarray:
        """Extract and normalize feature vectors"""
        feature_vectors = []
        
        for features in features_list:
            vec = [
                features.get('credit_score', 650) / 850,  # Normalize
                features.get('annual_income', 500000) / 5000000,  # Normalize
                features.get('total_loan_amount', 0) / 5000000,
                features.get('active_loans', 0) / 10,
                features.get('payment_consistency', 0.9),
                features.get('credit_utilization', 0.3),
                min(features.get('account_age_months', 12) / 120, 1),
                features.get('transaction_frequency', 10) / 100,
                features.get('avg_transaction_amount', 5000) / 100000,
                features.get('digital_engagement_score', 0.5)
            ]
            feature_vectors.append(vec)
        
        return np.array(feature_vectors)
    
    def _map_clusters_to_segments(self, X: np.ndarray, labels: np.ndarray) -> None:
        """Map K-Means clusters to business segments"""
        cluster_stats = {}
        
        for cluster_id in range(self.N_CLUSTERS):
            cluster_mask = labels == cluster_id
            cluster_data = X[cluster_mask]
            
            if len(cluster_data) == 0:
                continue
            
            # Calculate cluster characteristics
            avg_credit = np.mean(cluster_data[:, 0]) * 850
            avg_income = np.mean(cluster_data[:, 1]) * 5000000
            avg_loans = np.mean(cluster_data[:, 3]) * 10
            
            cluster_stats[cluster_id] = {
                'credit_score': avg_credit,
                'income': avg_income,
                'active_loans': avg_loans,
                'size': len(cluster_data)
            }
        
        # Sort clusters by credit score (descending)
        sorted_clusters = sorted(
            cluster_stats.items(),
            key=lambda x: x[1]['credit_score'],
            reverse=True
        )
        
        # Map to segments
        segment_order = [
            CustomerSegment.VIP,
            CustomerSegment.PREMIUM,
            CustomerSegment.STANDARD,
            CustomerSegment.GROWING,
            CustomerSegment.HIGH_RISK,
            CustomerSegment.AT_RISK
        ]
        
        for i, (cluster_id, _) in enumerate(sorted_clusters):
            if i < len(segment_order):
                self.cluster_to_segment[cluster_id] = segment_order[i]
            else:
                self.cluster_to_segment[cluster_id] = CustomerSegment.STANDARD
    
    def segment_customer(self, features: Dict[str, Any], 
                         customer_id: str = "unknown") -> CustomerSegmentationResult:
        """
        Segment a single customer
        
        Args:
            features: Customer features
            customer_id: Customer identifier
            
        Returns:
            CustomerSegmentationResult
        """
        if not self.is_trained:
            # Use rule-based segmentation if model not trained
            return self._rule_based_segmentation(features, customer_id)
        
        # Prepare features
        X = self._prepare_features([features])
        X_scaled = self.scaler.transform(X)
        
        # Predict cluster
        cluster_id = int(self.model.predict(X_scaled)[0])
        
        # Calculate confidence (distance to cluster center)
        distances = self.model.transform(X_scaled)[0]
        min_distance = distances[cluster_id]
        confidence = 1.0 / (1.0 + min_distance)
        
        # Map to segment
        segment = self.cluster_to_segment.get(cluster_id, CustomerSegment.STANDARD)
        profile = self.SEGMENT_PROFILES[segment]
        
        # Calculate vs segment average
        vs_segment = self._compare_to_segment(features, segment)
        
        # Estimate LTV
        ltv = self._estimate_ltv(features, segment)
        
        # Churn risk
        churn_risk = self._assess_churn_risk(features, segment)
        
        return CustomerSegmentationResult(
            customer_id=customer_id,
            segment=segment,
            segment_name=profile.name,
            cluster_id=cluster_id,
            cluster_confidence=round(confidence, 3),
            vs_segment_avg=vs_segment,
            lifetime_value_estimate=ltv,
            churn_risk=churn_risk,
            segmented_at=datetime.utcnow()
        )
    
    def _rule_based_segmentation(self, features: Dict[str, Any], 
                                  customer_id: str) -> CustomerSegmentationResult:
        """Rule-based segmentation when ML model is not available"""
        credit_score = features.get('credit_score', 650)
        income = features.get('annual_income', 500000)
        
        # Simple rules
        if credit_score >= 750 and income >= 1500000:
            segment = CustomerSegment.VIP
        elif credit_score >= 700 and income >= 800000:
            segment = CustomerSegment.PREMIUM
        elif credit_score >= 650:
            segment = CustomerSegment.STANDARD
        elif credit_score >= 600 and features.get('active_loans', 0) <= 2:
            segment = CustomerSegment.GROWING
        elif credit_score >= 500:
            segment = CustomerSegment.HIGH_RISK
        else:
            segment = CustomerSegment.AT_RISK
        
        profile = self.SEGMENT_PROFILES[segment]
        
        return CustomerSegmentationResult(
            customer_id=customer_id,
            segment=segment,
            segment_name=profile.name,
            cluster_id=-1,
            cluster_confidence=0.5,
            vs_segment_avg={},
            lifetime_value_estimate=self._estimate_ltv(features, segment),
            churn_risk="medium",
            segmented_at=datetime.utcnow()
        )
    
    def _compare_to_segment(self, features: Dict[str, Any], 
                            segment: CustomerSegment) -> Dict[str, Any]:
        """Compare customer to segment average"""
        profile = self.SEGMENT_PROFILES[segment]
        
        return {
            'credit_score_diff': features.get('credit_score', 650) - profile.avg_credit_score,
            'income_pct': (features.get('annual_income', 500000) / profile.avg_income) * 100,
            'loan_amount_pct': (features.get('total_loan_amount', 0) / max(profile.avg_loan_amount, 1)) * 100
        }
    
    def _estimate_ltv(self, features: Dict[str, Any], 
                      segment: CustomerSegment) -> float:
        """Estimate customer lifetime value"""
        income = features.get('annual_income', 500000)
        credit_score = features.get('credit_score', 650)
        
        # Base LTV on income
        base_ltv = income * 0.1  # 10% of income as potential annual revenue
        
        # Credit score multiplier
        if credit_score >= 750:
            multiplier = 3.0
        elif credit_score >= 700:
            multiplier = 2.5
        elif credit_score >= 650:
            multiplier = 2.0
        elif credit_score >= 600:
            multiplier = 1.5
        else:
            multiplier = 1.0
        
        # Segment adjustment
        segment_multipliers = {
            CustomerSegment.VIP: 5.0,
            CustomerSegment.PREMIUM: 3.0,
            CustomerSegment.STANDARD: 2.0,
            CustomerSegment.GROWING: 2.5,
            CustomerSegment.HIGH_RISK: 1.0,
            CustomerSegment.AT_RISK: 0.5
        }
        
        return base_ltv * multiplier * segment_multipliers.get(segment, 1.0)
    
    def _assess_churn_risk(self, features: Dict[str, Any], 
                           segment: CustomerSegment) -> str:
        """Assess churn risk"""
        risk_factors = 0
        
        if features.get('payment_consistency', 1.0) < 0.8:
            risk_factors += 1
        if features.get('digital_engagement_score', 0.5) < 0.3:
            risk_factors += 1
        if features.get('active_loans', 0) == 0:
            risk_factors += 1
        
        if segment in [CustomerSegment.AT_RISK, CustomerSegment.HIGH_RISK]:
            risk_factors += 1
        
        if risk_factors >= 3:
            return "high"
        elif risk_factors >= 1:
            return "medium"
        return "low"
    
    def get_segment_profile(self, segment: CustomerSegment) -> SegmentProfile:
        """Get profile for a segment"""
        return self.SEGMENT_PROFILES[segment]
    
    def get_all_segments(self) -> List[SegmentProfile]:
        """Get all segment profiles"""
        return list(self.SEGMENT_PROFILES.values())
    
    def batch_segment(self, customers: List[Dict[str, Any]]) -> List[CustomerSegmentationResult]:
        """Segment multiple customers"""
        return [
            self.segment_customer(c['features'], c.get('id', 'unknown'))
            for c in customers
        ]


# Singleton instance
_segmentation = None


def get_segmentation(model_path: Optional[str] = None) -> CustomerSegmentation:
    """Get or create singleton segmentation instance"""
    global _segmentation
    if _segmentation is None:
        _segmentation = CustomerSegmentation(model_path)
    return _segmentation
