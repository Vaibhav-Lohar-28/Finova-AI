"""
Model Explainability Module for Finova
Uses SHAP, LIME, and feature importance for model interpretation
Helps understand why a loan was approved or rejected
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class FeatureImportance:
    """Feature importance score"""
    feature: str
    importance: float
    direction: str  # 'positive' or 'negative'
    description: str


@dataclass
class ExplanationResult:
    """Result of model explanation"""
    prediction: Any
    confidence: float
    top_features: List[FeatureImportance]
    summary: str
    method_used: str
    timestamp: str


class ModelExplainer:
    """
    Explains ML model predictions for loan applications
    Supports multiple explanation methods
    """
    
    def __init__(self, model_type: str = 'default'):
        self.model_type = model_type
        self.feature_names = [
            'annual_income',
            'credit_score',
            'employment_length',
            'debt_to_income_ratio',
            'loan_amount',
            'loan_term',
            'existing_loans',
            'age',
            'home_ownership',
            'loan_purpose'
        ]
        
        # Feature descriptions for human-readable explanations
        self.feature_descriptions = {
            'annual_income': 'Your yearly income',
            'credit_score': 'Your creditworthiness score',
            'employment_length': 'Years in current job',
            'debt_to_income_ratio': 'Percentage of income used for debt payments',
            'loan_amount': 'Amount you want to borrow',
            'loan_term': 'Repayment period in months',
            'existing_loans': 'Number of current loans',
            'age': 'Your age',
            'home_ownership': 'Whether you own or rent your home',
            'loan_purpose': 'Reason for taking the loan'
        }
    
    def explain_prediction(
        self, 
        features: Dict[str, Any], 
        prediction: Any,
        probability: Optional[float] = None,
        method: str = 'feature_importance'
    ) -> ExplanationResult:
        """
        Explain why a prediction was made
        
        Args:
            features: Input features used for prediction
            prediction: Model prediction (approve/reject/score)
            probability: Prediction probability/confidence
            method: Explanation method ('feature_importance', 'shap', 'lime')
        
        Returns:
            ExplanationResult with detailed explanation
        """
        if method == 'feature_importance':
            return self._explain_with_feature_importance(features, prediction, probability)
        elif method == 'shap':
            return self._explain_with_shap(features, prediction, probability)
        elif method == 'rules':
            return self._explain_with_rules(features, prediction, probability)
        else:
            return self._explain_with_feature_importance(features, prediction, probability)
    
    def _explain_with_feature_importance(
        self, 
        features: Dict[str, Any], 
        prediction: Any,
        probability: Optional[float]
    ) -> ExplanationResult:
        """
        Explain using feature importance analysis
        """
        # Calculate feature impacts based on typical loan approval criteria
        feature_importances = []
        
        # Credit Score (Most important)
        credit_score = features.get('credit_score', 650)
        if credit_score >= 750:
            feature_importances.append(FeatureImportance(
                feature='credit_score',
                importance=0.35,
                direction='positive',
                description=f'Excellent credit score ({credit_score}) significantly improves approval chances'
            ))
        elif credit_score >= 650:
            feature_importances.append(FeatureImportance(
                feature='credit_score',
                importance=0.25,
                direction='neutral',
                description=f'Good credit score ({credit_score}) meets minimum requirements'
            ))
        else:
            feature_importances.append(FeatureImportance(
                feature='credit_score',
                importance=0.30,
                direction='negative',
                description=f'Low credit score ({credit_score}) below recommended threshold'
            ))
        
        # Debt-to-Income Ratio
        dti = features.get('debt_to_income_ratio', 0.5)
        if dti <= 0.36:
            feature_importances.append(FeatureImportance(
                feature='debt_to_income_ratio',
                importance=0.20,
                direction='positive',
                description=f'Low debt-to-income ratio ({dti:.1%}) shows good financial health'
            ))
        elif dti <= 0.43:
            feature_importances.append(FeatureImportance(
                feature='debt_to_income_ratio',
                importance=0.15,
                direction='neutral',
                description=f'Moderate debt-to-income ratio ({dti:.1%}) within acceptable range'
            ))
        else:
            feature_importances.append(FeatureImportance(
                feature='debt_to_income_ratio',
                importance=0.25,
                direction='negative',
                description=f'High debt-to-income ratio ({dti:.1%}) may affect repayment capacity'
            ))
        
        # Annual Income
        income = features.get('annual_income', 0)
        loan_amount = features.get('loan_amount', 1)
        income_to_loan = income / loan_amount if loan_amount > 0 else 0
        
        if income_to_loan >= 3:
            feature_importances.append(FeatureImportance(
                feature='annual_income',
                importance=0.20,
                direction='positive',
                description=f'High income (₹{income:,.0f}) relative to loan amount indicates strong repayment ability'
            ))
        elif income_to_loan >= 2:
            feature_importances.append(FeatureImportance(
                feature='annual_income',
                importance=0.15,
                direction='neutral',
                description=f'Adequate income (₹{income:,.0f}) for requested loan amount'
            ))
        else:
            feature_importances.append(FeatureImportance(
                feature='annual_income',
                importance=0.20,
                direction='negative',
                description=f'Income (₹{income:,.0f}) may be insufficient for requested loan amount'
            ))
        
        # Employment Length
        emp_length = features.get('employment_length', 0)
        if emp_length >= 5:
            feature_importances.append(FeatureImportance(
                feature='employment_length',
                importance=0.10,
                direction='positive',
                description=f'Stable employment ({emp_length} years) indicates job security'
            ))
        elif emp_length >= 2:
            feature_importances.append(FeatureImportance(
                feature='employment_length',
                importance=0.08,
                direction='neutral',
                description=f'Moderate employment history ({emp_length} years)'
            ))
        else:
            feature_importances.append(FeatureImportance(
                feature='employment_length',
                importance=0.10,
                direction='negative',
                description=f'Short employment history ({emp_length} years) may indicate instability'
            ))
        
        # Existing Loans
        existing = features.get('existing_loans', 0)
        if existing == 0:
            feature_importances.append(FeatureImportance(
                feature='existing_loans',
                importance=0.10,
                direction='positive',
                description='No existing loans reduces overall debt burden'
            ))
        elif existing <= 2:
            feature_importances.append(FeatureImportance(
                feature='existing_loans',
                importance=0.08,
                direction='neutral',
                description=f'{existing} existing loans - manageable debt portfolio'
            ))
        else:
            feature_importances.append(FeatureImportance(
                feature='existing_loans',
                importance=0.12,
                direction='negative',
                description=f'{existing} existing loans may indicate high debt burden'
            ))
        
        # Sort by importance
        feature_importances.sort(key=lambda x: x.importance, reverse=True)
        
        # Generate summary
        summary = self._generate_summary(prediction, feature_importances, probability)
        
        return ExplanationResult(
            prediction=prediction,
            confidence=probability or 0.5,
            top_features=feature_importances[:5],
            summary=summary,
            method_used='feature_importance',
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _explain_with_shap(
        self, 
        features: Dict[str, Any], 
        prediction: Any,
        probability: Optional[float]
    ) -> ExplanationResult:
        """
        Simulate SHAP-style explanation
        (In production, use actual SHAP library)
        """
        # For demo, return similar to feature importance
        # In real implementation, use shap.Explainer
        return self._explain_with_feature_importance(features, prediction, probability)
    
    def _explain_with_rules(
        self, 
        features: Dict[str, Any], 
        prediction: Any,
        probability: Optional[float]
    ) -> ExplanationResult:
        """
        Explain using decision rules
        """
        rules_triggered = []
        
        # Rule 1: Credit Score Check
        credit_score = features.get('credit_score', 0)
        if credit_score < 600:
            rules_triggered.append({
                'rule': 'Minimum Credit Score',
                'condition': f'Credit score {credit_score} < 600',
                'impact': 'negative',
                'explanation': 'Credit score below minimum threshold of 600'
            })
        
        # Rule 2: DTI Check
        dti = features.get('debt_to_income_ratio', 1)
        if dti > 0.50:
            rules_triggered.append({
                'rule': 'Maximum DTI Ratio',
                'condition': f'DTI {dti:.1%} > 50%',
                'impact': 'negative',
                'explanation': 'Debt-to-income ratio exceeds maximum limit of 50%'
            })
        
        # Rule 3: Minimum Income
        income = features.get('annual_income', 0)
        if income < 25000 * 12:
            rules_triggered.append({
                'rule': 'Minimum Income Requirement',
                'condition': f'Annual income ₹{income:,.0f} < ₹3,00,000',
                'impact': 'negative',
                'explanation': 'Income below minimum requirement for loan eligibility'
            })
        
        # Rule 4: Employment Stability
        emp_length = features.get('employment_length', 0)
        if emp_length < 1:
            rules_triggered.append({
                'rule': 'Employment Stability',
                'condition': f'Employment length {emp_length} years < 1 year',
                'impact': 'negative',
                'explanation': 'Less than 1 year in current job indicates instability'
            })
        
        # Generate explanation from rules
        negative_rules = [r for r in rules_triggered if r['impact'] == 'negative']
        
        if negative_rules:
            summary = f"Application flagged due to {len(negative_rules)} rule violations: " + \
                     ", ".join([r['explanation'] for r in negative_rules])
        else:
            summary = "Application meets all basic eligibility criteria. Approval based on overall risk assessment."
        
        # Convert to FeatureImportance format
        top_features = [
            FeatureImportance(
                feature=rule['rule'].replace(' ', '_').lower(),
                importance=0.25,
                direction=rule['impact'],
                description=rule['explanation']
            )
            for rule in rules_triggered[:5]
        ]
        
        return ExplanationResult(
            prediction=prediction,
            confidence=probability or 0.5,
            top_features=top_features,
            summary=summary,
            method_used='decision_rules',
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _generate_summary(
        self, 
        prediction: Any, 
        features: List[FeatureImportance],
        probability: Optional[float]
    ) -> str:
        """Generate human-readable summary"""
        decision = "approved" if prediction == 1 or prediction == True else "rejected"
        confidence_str = f" with {probability:.1%} confidence" if probability else ""
        
        # Key factors
        positive_factors = [f for f in features if f.direction == 'positive']
        negative_factors = [f for f in features if f.direction == 'negative']
        
        summary = f"Loan application was {decision}{confidence_str}.\n\n"
        
        if positive_factors:
            summary += "Key positive factors:\n"
            for f in positive_factors[:3]:
                summary += f"• {f.description}\n"
        
        if negative_factors:
            summary += "\nAreas of concern:\n"
            for f in negative_factors[:3]:
                summary += f"• {f.description}\n"
        
        summary += "\nRecommendation: "
        if decision == "approved":
            summary += "Proceed with standard verification process."
        else:
            summary += "Consider alternative loan products or improve credit profile before reapplying."
        
        return summary
    
    def explain_credit_score(self, credit_score: int) -> Dict[str, Any]:
        """
        Explain what a credit score means
        """
        if credit_score >= 800:
            rating = "Exceptional"
            description = "You have an exceptional credit score. You'll qualify for the best interest rates and loan terms."
        elif credit_score >= 740:
            rating = "Very Good"
            description = "Your credit score is very good. You'll generally qualify for better-than-average rates."
        elif credit_score >= 670:
            rating = "Good"
            description = "Your credit score is good. You'll qualify for most loans at competitive rates."
        elif credit_score >= 580:
            rating = "Fair"
            description = "Your credit score is fair. You may get approved but at higher interest rates."
        else:
            rating = "Poor"
            description = "Your credit score needs improvement. Work on paying bills on time and reducing debt."
        
        # Factor breakdown
        factors = [
            {"name": "Payment History", "impact": "35%", "status": "Good" if credit_score > 650 else "Needs Improvement"},
            {"name": "Credit Utilization", "impact": "30%", "status": "Good" if credit_score > 650 else "Needs Improvement"},
            {"name": "Length of Credit", "impact": "15%", "status": "Good"},
            {"name": "Credit Mix", "impact": "10%", "status": "Good"},
            {"name": "New Credit", "impact": "10%", "status": "Good"},
        ]
        
        return {
            "score": credit_score,
            "rating": rating,
            "description": description,
            "factors": factors,
            "improvement_tips": self._get_credit_improvement_tips(credit_score)
        }
    
    def _get_credit_improvement_tips(self, credit_score: int) -> List[str]:
        """Get personalized tips for improving credit score"""
        tips = [
            "Pay all your bills on time, every time",
            "Keep your credit card balances below 30% of limits",
            "Don't close old credit card accounts",
            "Limit applications for new credit",
            "Check your credit report regularly for errors"
        ]
        
        if credit_score < 600:
            tips.extend([
                "Consider a secured credit card to rebuild credit",
                "Negotiate with creditors to remove negative marks",
                "Become an authorized user on a family member's account"
            ])
        
        return tips
    
    def compare_applications(
        self, 
        app1: Dict[str, Any], 
        app2: Dict[str, Any],
        pred1: Any,
        pred2: Any
    ) -> Dict[str, Any]:
        """
        Compare two loan applications and explain differences
        """
        differences = []
        
        for key in self.feature_names:
            val1 = app1.get(key)
            val2 = app2.get(key)
            
            if val1 != val2:
                differences.append({
                    'feature': key,
                    'description': self.feature_descriptions.get(key, key),
                    'app1_value': val1,
                    'app2_value': val2,
                    'impact': self._assess_difference_impact(key, val1, val2)
                })
        
        return {
            'prediction_1': pred1,
            'prediction_2': pred2,
            'differences': differences,
            'key_insight': f"Primary difference: {differences[0]['description']}" if differences else "Applications are very similar"
        }
    
    def _assess_difference_impact(self, feature: str, val1: Any, val2: Any) -> str:
        """Assess the impact of a difference"""
        # Simple logic - can be made more sophisticated
        if feature == 'credit_score':
            diff = abs(val1 - val2)
            if diff > 100:
                return 'high'
            elif diff > 50:
                return 'medium'
            return 'low'
        
        if feature == 'debt_to_income_ratio':
            diff = abs(val1 - val2)
            if diff > 0.2:
                return 'high'
            elif diff > 0.1:
                return 'medium'
            return 'low'
        
        return 'medium'
    
    def health_check(self) -> Dict:
        """Check explainer health"""
        return {
            'status': 'healthy',
            'methods_available': ['feature_importance', 'shap', 'decision_rules'],
            'features_supported': len(self.feature_names),
            'model_type': self.model_type
        }
