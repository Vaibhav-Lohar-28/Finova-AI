"""
A/B Testing Framework for ML Models
Compare model performance in production
Test new models against baseline before full rollout
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class TestStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class Variant:
    """A test variant (model version)"""
    id: str
    name: str
    model: Any
    traffic_percentage: float  # 0.0 to 1.0
    metrics: Dict[str, List[float]] = field(default_factory=dict)
    sample_count: int = 0


@dataclass
class Experiment:
    """A/B Test experiment definition"""
    id: str
    name: str
    description: str
    variants: List[Variant]
    primary_metric: str
    secondary_metrics: List[str]
    min_samples: int
    max_duration_days: int
    status: TestStatus = TestStatus.PENDING
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    winner: Optional[str] = None
    confidence_level: float = 0.95


class ABTestManager:
    """
    Manages A/B tests for ML models
    Supports statistical significance testing and automatic winner selection
    """
    
    def __init__(self):
        self.experiments: Dict[str, Experiment] = {}
        self.results_store: Dict[str, List[Dict]] = {}  # experiment_id -> results
        self._load_active_experiments()
    
    def _load_active_experiments(self):
        """Load any active experiments from storage"""
        # In production, load from database
        logger.info("A/B Test Manager initialized")
    
    def create_experiment(
        self,
        name: str,
        description: str,
        control_model: Any,
        treatment_model: Any,
        traffic_split: float = 0.5,
        primary_metric: str = 'accuracy',
        secondary_metrics: Optional[List[str]] = None,
        min_samples: int = 1000,
        max_duration_days: int = 30
    ) -> str:
        """
        Create a new A/B test experiment
        
        Args:
            name: Experiment name
            description: Experiment description
            control_model: Current production model (A)
            treatment_model: New model to test (B)
            traffic_split: Percentage of traffic to treatment (0.0 to 1.0)
            primary_metric: Main metric to compare
            secondary_metrics: Additional metrics to track
            min_samples: Minimum samples before declaring winner
            max_duration_days: Maximum test duration
        
        Returns:
            experiment_id: Unique identifier for the experiment
        """
        experiment_id = f"exp_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        
        if secondary_metrics is None:
            secondary_metrics = ['precision', 'recall', 'f1_score']
        
        # Create variants
        control_variant = Variant(
            id=f"{experiment_id}_control",
            name="Control (A)",
            model=control_model,
            traffic_percentage=1.0 - traffic_split
        )
        
        treatment_variant = Variant(
            id=f"{experiment_id}_treatment",
            name="Treatment (B)",
            model=treatment_model,
            traffic_percentage=traffic_split
        )
        
        experiment = Experiment(
            id=experiment_id,
            name=name,
            description=description,
            variants=[control_variant, treatment_variant],
            primary_metric=primary_metric,
            secondary_metrics=secondary_metrics,
            min_samples=min_samples,
            max_duration_days=max_duration_days
        )
        
        self.experiments[experiment_id] = experiment
        self.results_store[experiment_id] = []
        
        logger.info(f"Created experiment: {experiment_id}")
        return experiment_id
    
    def start_experiment(self, experiment_id: str) -> bool:
        """Start an experiment"""
        if experiment_id not in self.experiments:
            logger.error(f"Experiment not found: {experiment_id}")
            return False
        
        experiment = self.experiments[experiment_id]
        
        if experiment.status != TestStatus.PENDING:
            logger.warning(f"Experiment {experiment_id} already started")
            return False
        
        experiment.status = TestStatus.RUNNING
        experiment.start_time = datetime.utcnow()
        
        logger.info(f"Started experiment: {experiment_id}")
        return True
    
    def get_variant_for_request(self, experiment_id: str, user_id: Optional[str] = None) -> Optional[Variant]:
        """
        Determine which variant to use for a request
        Uses consistent hashing for user stickiness
        """
        if experiment_id not in self.experiments:
            return None
        
        experiment = self.experiments[experiment_id]
        
        if experiment.status != TestStatus.RUNNING:
            return None
        
        # Check if experiment should end
        if self._should_end_experiment(experiment):
            self._end_experiment(experiment_id)
            return experiment.variants[0]  # Return control
        
        # Deterministic variant assignment based on user_id
        if user_id:
            hash_val = hash(f"{experiment_id}_{user_id}") % 100
            cumulative = 0
            for variant in experiment.variants:
                cumulative += variant.traffic_percentage * 100
                if hash_val < cumulative:
                    return variant
        
        # Random assignment if no user_id
        return np.random.choice(experiment.variants, 
                                p=[v.traffic_percentage for v in experiment.variants])
    
    def _should_end_experiment(self, experiment: Experiment) -> bool:
        """Check if experiment should end"""
        if not experiment.start_time:
            return False
        
        # Check duration
        elapsed = datetime.utcnow() - experiment.start_time
        if elapsed.days >= experiment.max_duration_days:
            return True
        
        # Check sample size
        total_samples = sum(v.sample_count for v in experiment.variants)
        if total_samples >= experiment.min_samples * 2:  # Both variants have enough
            # Check statistical significance
            return self._check_statistical_significance(experiment)
        
        return False
    
    def _check_statistical_significance(self, experiment: Experiment) -> bool:
        """Check if results are statistically significant"""
        if len(experiment.variants) != 2:
            return False
        
        control = experiment.variants[0]
        treatment = experiment.variants[1]
        
        # Need minimum samples
        if control.sample_count < experiment.min_samples or \
           treatment.sample_count < experiment.min_samples:
            return False
        
        # Get primary metric values
        control_metrics = control.metrics.get(experiment.primary_metric, [])
        treatment_metrics = treatment.metrics.get(experiment.primary_metric, [])
        
        if len(control_metrics) < 30 or len(treatment_metrics) < 30:
            return False
        
        # Perform t-test
        from scipy import stats
        t_stat, p_value = stats.ttest_ind(treatment_metrics, control_metrics)
        
        # Check if significant
        return p_value < (1 - experiment.confidence_level)
    
    def record_result(
        self, 
        experiment_id: str, 
        variant_id: str, 
        metrics: Dict[str, float],
        metadata: Optional[Dict] = None
    ):
        """Record a prediction result for analysis"""
        if experiment_id not in self.experiments:
            return
        
        experiment = self.experiments[experiment_id]
        
        # Find variant
        variant = next((v for v in experiment.variants if v.id == variant_id), None)
        if not variant:
            return
        
        # Update variant metrics
        variant.sample_count += 1
        for metric_name, value in metrics.items():
            if metric_name not in variant.metrics:
                variant.metrics[metric_name] = []
            variant.metrics[metric_name].append(value)
        
        # Store detailed result
        result = {
            'timestamp': datetime.utcnow().isoformat(),
            'variant_id': variant_id,
            'metrics': metrics,
            'metadata': metadata or {}
        }
        self.results_store[experiment_id].append(result)
    
    def get_experiment_results(self, experiment_id: str) -> Optional[Dict]:
        """Get current results for an experiment"""
        if experiment_id not in self.experiments:
            return None
        
        experiment = self.experiments[experiment_id]
        
        variant_results = []
        for variant in experiment.variants:
            metrics_summary = {}
            for metric_name, values in variant.metrics.items():
                if values:
                    metrics_summary[metric_name] = {
                        'mean': np.mean(values),
                        'std': np.std(values),
                        'count': len(values),
                        'min': np.min(values),
                        'max': np.max(values)
                    }
            
            variant_results.append({
                'id': variant.id,
                'name': variant.name,
                'traffic_percentage': variant.traffic_percentage,
                'sample_count': variant.sample_count,
                'metrics': metrics_summary
            })
        
        # Calculate lift if we have results
        lift_analysis = None
        if len(variant_results) == 2:
            lift_analysis = self._calculate_lift(
                variant_results[0],
                variant_results[1],
                experiment.primary_metric
            )
        
        return {
            'experiment_id': experiment_id,
            'name': experiment.name,
            'status': experiment.status.value,
            'start_time': experiment.start_time.isoformat() if experiment.start_time else None,
            'duration_days': (datetime.utcnow() - experiment.start_time).days if experiment.start_time else 0,
            'primary_metric': experiment.primary_metric,
            'variants': variant_results,
            'lift_analysis': lift_analysis,
            'total_samples': sum(v['sample_count'] for v in variant_results),
            'recommendation': self._generate_recommendation(experiment)
        }
    
    def _calculate_lift(self, control: Dict, treatment: Dict, metric: str) -> Dict:
        """Calculate lift of treatment over control"""
        control_mean = control['metrics'].get(metric, {}).get('mean', 0)
        treatment_mean = treatment['metrics'].get(metric, {}).get('mean', 0)
        
        if control_mean == 0:
            return {'lift_percentage': 0, 'absolute_lift': 0}
        
        lift_percentage = ((treatment_mean - control_mean) / control_mean) * 100
        absolute_lift = treatment_mean - control_mean
        
        return {
            'lift_percentage': round(lift_percentage, 2),
            'absolute_lift': round(absolute_lift, 4),
            'control_mean': round(control_mean, 4),
            'treatment_mean': round(treatment_mean, 4),
            'metric': metric
        }
    
    def _generate_recommendation(self, experiment: Experiment) -> str:
        """Generate recommendation based on current results"""
        if experiment.status != TestStatus.RUNNING and experiment.status != TestStatus.COMPLETED:
            return "Experiment not yet started"
        
        if experiment.winner:
            return f"Winner declared: {experiment.winner}"
        
        results = self.get_experiment_results(experiment.id)
        if not results or not results['lift_analysis']:
            return "Insufficient data for recommendation"
        
        lift = results['lift_analysis']['lift_percentage']
        total_samples = results['total_samples']
        
        if total_samples < experiment.min_samples:
            return f"Continue test - need {experiment.min_samples - total_samples} more samples"
        
        if lift > 5:
            return f"Strong recommendation: Roll out treatment (+{lift:.1f}% lift)"
        elif lift > 2:
            return f"Moderate recommendation: Consider rolling out treatment (+{lift:.1f}% lift)"
        elif lift > -2:
            return "No significant difference - can roll out either variant"
        else:
            return f"Recommendation: Keep control (treatment is {lift:.1f}% worse)"
    
    def _end_experiment(self, experiment_id: str):
        """End an experiment and determine winner"""
        experiment = self.experiments[experiment_id]
        experiment.status = TestStatus.COMPLETED
        experiment.end_time = datetime.utcnow()
        
        # Determine winner
        if len(experiment.variants) == 2:
            control = experiment.variants[0]
            treatment = experiment.variants[1]
            
            control_metric = np.mean(control.metrics.get(experiment.primary_metric, [0]))
            treatment_metric = np.mean(treatment.metrics.get(experiment.primary_metric, [0]))
            
            if treatment_metric > control_metric:
                experiment.winner = treatment.name
            else:
                experiment.winner = control.name
        
        logger.info(f"Experiment {experiment_id} completed. Winner: {experiment.winner}")
    
    def stop_experiment(self, experiment_id: str, reason: str = "manual") -> bool:
        """Manually stop an experiment"""
        if experiment_id not in self.experiments:
            return False
        
        experiment = self.experiments[experiment_id]
        experiment.status = TestStatus.CANCELLED
        experiment.end_time = datetime.utcnow()
        
        logger.info(f"Experiment {experiment_id} stopped: {reason}")
        return True
    
    def list_experiments(self, status: Optional[str] = None) -> List[Dict]:
        """List all experiments, optionally filtered by status"""
        experiments = []
        
        for exp_id, exp in self.experiments.items():
            if status and exp.status.value != status:
                continue
            
            experiments.append({
                'id': exp_id,
                'name': exp.name,
                'status': exp.status.value,
                'start_time': exp.start_time.isoformat() if exp.start_time else None,
                'winner': exp.winner,
                'variants': len(exp.variants),
                'total_samples': sum(v.sample_count for v in exp.variants)
            })
        
        return experiments
    
    def health_check(self) -> Dict:
        """Check A/B testing system health"""
        running_count = sum(1 for e in self.experiments.values() if e.status == TestStatus.RUNNING)
        completed_count = sum(1 for e in self.experiments.values() if e.status == TestStatus.COMPLETED)
        
        return {
            'status': 'healthy',
            'total_experiments': len(self.experiments),
            'running_experiments': running_count,
            'completed_experiments': completed_count,
            'total_samples_tested': sum(
                v.sample_count 
                for e in self.experiments.values() 
                for v in e.variants
            )
        }


# Utility functions
def calculate_sample_size(
    baseline_rate: float,
    expected_lift: float,
    alpha: float = 0.05,
    power: float = 0.8
) -> int:
    """
    Calculate required sample size for A/B test
    
    Args:
        baseline_rate: Current conversion/accuracy rate
        expected_lift: Expected improvement (e.g., 0.1 for 10%)
        alpha: Significance level (default 0.05)
        power: Statistical power (default 0.8)
    
    Returns:
        Required sample size per variant
    """
    from scipy.stats import norm
    
    p1 = baseline_rate
    p2 = baseline_rate * (1 + expected_lift)
    
    z_alpha = norm.ppf(1 - alpha / 2)
    z_beta = norm.ppf(power)
    
    pooled_p = (p1 + p2) / 2
    
    n = (
        2 * pooled_p * (1 - pooled_p) * (z_alpha + z_beta) ** 2
    ) / (p1 - p2) ** 2
    
    return int(np.ceil(n))


# Singleton instance
_ab_test_manager = None


def get_ab_test_manager() -> ABTestManager:
    """Get or create A/B test manager instance"""
    global _ab_test_manager
    if _ab_test_manager is None:
        _ab_test_manager = ABTestManager()
    return _ab_test_manager
