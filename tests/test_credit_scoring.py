"""
Tests for Credit Scoring & Segmentation System
"""
import pytest
from datetime import datetime

from src.backend.app.ml.credit_scoring import (
    CreditScorer,
    CustomerSegmentation,
    CreditScoreRequest,
    CreditScoreResult,
    CustomerSegment
)


class TestCreditScorer:
    """Test credit scoring functionality"""
    
    @pytest.fixture
    def scorer(self):
        return CreditScorer()
    
    @pytest.fixture
    def excellent_credit_request(self):
        return CreditScoreRequest(
            annual_income=2000000,
            employment_length=10,
            fico_score=780,
            total_accounts=15,
            open_accounts=8,
            on_time_payments=100,
            late_payments_30d=0,
            late_payments_60d=0,
            late_payments_90d=0,
            revolving_balance=10000,
            revolving_limit=200000,
            total_loan_amount=500000,
            active_loans=2,
            delinquencies_2yrs=0,
            bankruptcies=0,
            public_records=0,
            inquiries_last_6m=0,
            home_ownership="OWN",
            mortgage_accounts=1,
            existing_customer=True,
            previous_loans_paid=5
        )
    
    @pytest.fixture
    def poor_credit_request(self):
        return CreditScoreRequest(
            annual_income=300000,
            employment_length=1,
            fico_score=550,
            total_accounts=3,
            open_accounts=2,
            on_time_payments=10,
            late_payments_30d=5,
            late_payments_60d=2,
            late_payments_90d=1,
            revolving_balance=80000,
            revolving_limit=100000,
            total_loan_amount=200000,
            active_loans=3,
            delinquencies_2yrs=8,
            bankruptcies=1,
            public_records=2,
            inquiries_last_6m=5,
            home_ownership="RENT",
            mortgage_accounts=0,
            existing_customer=False,
            previous_loans_paid=0
        )
    
    def test_credit_score_range(self, scorer, excellent_credit_request):
        """Test that credit score is within valid range"""
        result = scorer.calculate_score(excellent_credit_request)
        
        assert 300 <= result.score <= 850
        assert isinstance(result.score, int)
    
    def test_excellent_credit_score(self, scorer, excellent_credit_request):
        """Test excellent credit profile gets high score"""
        result = scorer.calculate_score(excellent_credit_request)
        
        assert result.score >= 700
        assert result.range.value in ['excellent', 'good']
        assert result.risk_category == 'low'
        assert result.default_probability < 0.1
    
    def test_poor_credit_score(self, scorer, poor_credit_request):
        """Test poor credit profile gets low score"""
        result = scorer.calculate_score(poor_credit_request)
        
        assert result.score < 600
        assert result.range.value in ['poor', 'very_poor']
        assert result.risk_category == 'high'
        assert result.default_probability > 0.3
    
    def test_credit_factors_present(self, scorer, excellent_credit_request):
        """Test that all credit factors are calculated"""
        result = scorer.calculate_score(excellent_credit_request)
        
        factor_names = [f.name for f in result.factors]
        expected_factors = [
            'Payment History',
            'Credit Utilization',
            'Credit History Length',
            'Credit Mix',
            'New Credit'
        ]
        
        for factor in expected_factors:
            assert factor in factor_names
    
    def test_improvement_tips_present(self, scorer, poor_credit_request):
        """Test that improvement tips are provided for poor credit"""
        result = scorer.calculate_score(poor_credit_request)
        
        assert len(result.improvement_tips) > 0
    
    def test_recommendations_present(self, scorer, excellent_credit_request):
        """Test that recommendations are provided"""
        result = scorer.calculate_score(excellent_credit_request)
        
        assert len(result.recommendations) > 0
        assert 'premium' in ' '.join(result.recommendations).lower() or 'eligible' in ' '.join(result.recommendations).lower()
    
    def test_payment_history_calculation(self, scorer):
        """Test payment history factor calculation"""
        request = CreditScoreRequest(
            annual_income=500000,
            on_time_payments=50,
            late_payments_30d=0,
            late_payments_60d=0,
            late_payments_90d=0
        )
        
        result = scorer.calculate_score(request)
        payment_factor = next(f for f in result.factors if f.name == 'Payment History')
        
        assert payment_factor.rating in ['excellent', 'good']
    
    def test_credit_utilization_calculation(self, scorer):
        """Test credit utilization factor calculation"""
        # Low utilization (good)
        request_low = CreditScoreRequest(
            annual_income=500000,
            revolving_balance=5000,
            revolving_limit=100000
        )
        result_low = scorer.calculate_score(request_low)
        factor_low = next(f for f in result_low.factors if f.name == 'Credit Utilization')
        
        # High utilization (bad)
        request_high = CreditScoreRequest(
            annual_income=500000,
            revolving_balance=90000,
            revolving_limit=100000
        )
        result_high = scorer.calculate_score(request_high)
        factor_high = next(f for f in result_high.factors if f.name == 'Credit Utilization')
        
        assert factor_low.score_contribution > factor_high.score_contribution
    
    def test_quick_score_function(self, scorer):
        """Test quick score function"""
        score = scorer.quick_score(
            annual_income=1000000,
            fico_score=720,
            on_time_payments=50
        )
        
        assert isinstance(score, int)
        assert 300 <= score <= 850


class TestCustomerSegmentation:
    """Test customer segmentation functionality"""
    
    @pytest.fixture
    def segmentation(self):
        return CustomerSegmentation()
    
    @pytest.fixture
    def vip_customer_features(self):
        return {
            'credit_score': 780,
            'annual_income': 2500000,
            'total_loan_amount': 1000000,
            'active_loans': 2,
            'payment_consistency': 0.98,
            'credit_utilization': 0.15,
            'account_age_months': 60,
            'transaction_frequency': 50,
            'avg_transaction_amount': 50000,
            'digital_engagement_score': 0.9
        }
    
    @pytest.fixture
    def at_risk_customer_features(self):
        return {
            'credit_score': 520,
            'annual_income': 300000,
            'total_loan_amount': 300000,
            'active_loans': 4,
            'payment_consistency': 0.6,
            'credit_utilization': 0.85,
            'account_age_months': 12,
            'transaction_frequency': 5,
            'avg_transaction_amount': 2000,
            'digital_engagement_score': 0.2
        }
    
    def test_rule_based_segmentation_vip(self, segmentation, vip_customer_features):
        """Test VIP customer segmentation"""
        result = segmentation.segment_customer(vip_customer_features, "user_1")
        
        assert result.segment in [CustomerSegment.VIP, CustomerSegment.PREMIUM]
        assert result.churn_risk == 'low'
        assert result.lifetime_value_estimate > 50000
    
    def test_rule_based_segmentation_at_risk(self, segmentation, at_risk_customer_features):
        """Test at-risk customer segmentation"""
        result = segmentation.segment_customer(at_risk_customer_features, "user_2")
        
        assert result.segment in [CustomerSegment.AT_RISK, CustomerSegment.HIGH_RISK]
    
    def test_segment_profiles_exist(self, segmentation):
        """Test that all segment profiles are defined"""
        profiles = segmentation.get_all_segments()
        
        assert len(profiles) == 6
        
        segments = [p.segment for p in profiles]
        expected_segments = [
            CustomerSegment.VIP,
            CustomerSegment.PREMIUM,
            CustomerSegment.STANDARD,
            CustomerSegment.GROWING,
            CustomerSegment.HIGH_RISK,
            CustomerSegment.AT_RISK
        ]
        
        for segment in expected_segments:
            assert segment in segments
    
    def test_segment_profile_content(self, segmentation):
        """Test segment profile has required fields"""
        profile = segmentation.get_segment_profile(CustomerSegment.VIP)
        
        assert profile.segment == CustomerSegment.VIP
        assert profile.name
        assert profile.description
        assert profile.avg_credit_score > 0
        assert profile.interest_rate_range[0] < profile.interest_rate_range[1]
        assert profile.max_loan_multiplier > 0
    
    def test_lifetime_value_calculation(self, segmentation, vip_customer_features):
        """Test LTV estimation"""
        result = segmentation.segment_customer(vip_customer_features, "user_1")
        
        # VIP customers should have high LTV
        assert result.lifetime_value_estimate > 100000
    
    def test_churn_risk_assessment(self, segmentation):
        """Test churn risk assessment"""
        # Low engagement customer
        low_engagement = {
            'credit_score': 650,
            'annual_income': 500000,
            'payment_consistency': 0.7,
            'digital_engagement_score': 0.2,
            'active_loans': 0
        }
        
        result = segmentation.segment_customer(low_engagement, "user_3")
        assert result.churn_risk in ['medium', 'high']


class TestCreditScoreIntegration:
    """Integration tests for credit scoring system"""
    
    def test_credit_score_to_segment_consistency(self):
        """Test that credit score and segmentation are consistent"""
        scorer = CreditScorer()
        segmentation = CustomerSegmentation()
        
        # High credit score should map to premium/VIP segment
        high_credit_request = CreditScoreRequest(
            annual_income=2000000,
            fico_score=780,
            on_time_payments=100,
            revolving_balance=10000,
            revolving_limit=200000,
            payment_consistency=0.95
        )
        
        credit_result = scorer.calculate_score(high_credit_request)
        
        features = {
            'credit_score': credit_result.score,
            'annual_income': 2000000,
            'payment_consistency': 0.95,
            'credit_utilization': 0.05,
            'account_age_months': 60,
            'transaction_frequency': 30,
            'avg_transaction_amount': 30000,
            'digital_engagement_score': 0.8
        }
        
        segment_result = segmentation.segment_customer(features, "user_1")
        
        # High credit should correspond to premium segment
        assert credit_result.score > 700
        assert segment_result.segment in [CustomerSegment.VIP, CustomerSegment.PREMIUM]
    
    def test_default_probability_consistency(self):
        """Test default probability is consistent across systems"""
        scorer = CreditScorer()
        
        request = CreditScoreRequest(
            annual_income=1000000,
            fico_score=700,
            on_time_payments=50,
            late_payments_30d=1
        )
        
        result = scorer.calculate_score(request)
        
        # Medium credit should have medium risk
        if result.score >= 700:
            assert result.default_probability < 0.15
        elif result.score >= 650:
            assert 0.1 <= result.default_probability <= 0.25


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
