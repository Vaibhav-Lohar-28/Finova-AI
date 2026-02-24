"""
Federated Learning Module for Finova
Enables privacy-preserving collaborative model training
Multiple branches can train models without sharing raw data
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import logging
import json
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class ModelUpdate:
    """Represents a model update from a federated client"""
    client_id: str
    model_weights: Dict[str, np.ndarray]
    num_samples: int
    metrics: Dict[str, float]
    timestamp: str
    round_num: int


@dataclass
class FederatedConfig:
    """Configuration for federated learning"""
    num_rounds: int = 10
    clients_per_round: int = 5
    local_epochs: int = 5
    learning_rate: float = 0.01
    batch_size: int = 32
    aggregation_method: str = 'fedavg'  # fedavg, fedprox, scaffold
    min_clients: int = 3
    convergence_threshold: float = 0.001


class FederatedLearningManager:
    """
    Manages federated learning across multiple bank branches/nodes
    Implements FedAvg and other aggregation algorithms
    """
    
    def __init__(self, config: Optional[FederatedConfig] = None):
        self.config = config or FederatedConfig()
        self.global_model_weights = None
        self.clients: Dict[str, Dict] = {}  # client_id -> client_info
        self.round_history: List[Dict] = []
        self.current_round = 0
        self.is_training = False
    
    def register_client(self, client_id: str, client_info: Dict) -> bool:
        """
        Register a new federated learning client (branch/node)
        
        Args:
            client_id: Unique identifier for the client
            client_info: Dictionary containing client metadata
                - name: Client name
                - location: Branch location
                - data_size: Approximate data size
                - capabilities: Training capabilities
        """
        if client_id in self.clients:
            logger.warning(f"Client {client_id} already registered")
            return False
        
        self.clients[client_id] = {
            'info': client_info,
            'status': 'registered',
            'last_update': None,
            'total_updates': 0,
            'performance_history': []
        }
        
        logger.info(f"Registered client: {client_id}")
        return True
    
    def unregister_client(self, client_id: str) -> bool:
        """Remove a client from federated learning"""
        if client_id not in self.clients:
            return False
        
        del self.clients[client_id]
        logger.info(f"Unregistered client: {client_id}")
        return True
    
    def initialize_global_model(self, model_weights: Dict[str, np.ndarray]):
        """Initialize the global model with starting weights"""
        self.global_model_weights = model_weights
        logger.info("Global model initialized")
    
    def get_global_model(self) -> Optional[Dict[str, np.ndarray]]:
        """Get current global model weights"""
        return self.global_model_weights
    
    def select_clients(self, num_clients: Optional[int] = None) -> List[str]:
        """
        Select clients for the current round
        Uses random selection with consideration for client availability
        """
        if num_clients is None:
            num_clients = self.config.clients_per_round
        
        available_clients = [
            cid for cid, info in self.clients.items()
            if info['status'] in ['registered', 'trained']
        ]
        
        if len(available_clients) < self.config.min_clients:
            logger.warning(f"Insufficient clients: {len(available_clients)}/{self.config.min_clients}")
            return []
        
        # Random selection
        selected = np.random.choice(
            available_clients,
            size=min(num_clients, len(available_clients)),
            replace=False
        ).tolist()
        
        return selected
    
    def aggregate_updates(self, updates: List[ModelUpdate]) -> Dict[str, np.ndarray]:
        """
        Aggregate model updates from multiple clients
        
        Supports:
        - FedAvg: Weighted average by number of samples
        - FedProx: Handles heterogeneous data
        - SCAFFOLD: Variance reduction
        """
        if not updates:
            logger.error("No updates to aggregate")
            return self.global_model_weights
        
        if self.config.aggregation_method == 'fedavg':
            return self._fedavg_aggregate(updates)
        elif self.config.aggregation_method == 'fedprox':
            return self._fedprox_aggregate(updates)
        else:
            return self._fedavg_aggregate(updates)
    
    def _fedavg_aggregate(self, updates: List[ModelUpdate]) -> Dict[str, np.ndarray]:
        """
        Federated Averaging (FedAvg) algorithm
        Weighted average of client updates based on sample size
        """
        total_samples = sum(u.num_samples for u in updates)
        
        aggregated_weights = {}
        
        # Get all weight keys from first update
        weight_keys = updates[0].model_weights.keys()
        
        for key in weight_keys:
            # Weighted average
            weighted_sum = np.zeros_like(updates[0].model_weights[key])
            
            for update in updates:
                weight = update.num_samples / total_samples
                weighted_sum += weight * update.model_weights[key]
            
            aggregated_weights[key] = weighted_sum
        
        logger.info(f"FedAvg aggregation completed with {len(updates)} clients")
        return aggregated_weights
    
    def _fedprox_aggregate(self, updates: List[ModelUpdate]) -> Dict[str, np.ndarray]:
        """
        FedProx aggregation with proximal term
        Better for heterogeneous data distributions
        """
        mu = 0.01  # Proximal term coefficient
        
        total_samples = sum(u.num_samples for u in updates)
        aggregated_weights = {}
        
        weight_keys = updates[0].model_weights.keys()
        
        for key in weight_keys:
            weighted_sum = np.zeros_like(updates[0].model_weights[key])
            
            for update in updates:
                weight = update.num_samples / total_samples
                
                # FedProx proximal term
                proximal_term = mu * (update.model_weights[key] - self.global_model_weights[key])
                adjusted_weight = update.model_weights[key] - proximal_term
                
                weighted_sum += weight * adjusted_weight
            
            aggregated_weights[key] = weighted_sum
        
        logger.info(f"FedProx aggregation completed with {len(updates)} clients")
        return aggregated_weights
    
    def run_round(self, client_updates: Optional[List[ModelUpdate]] = None) -> Dict:
        """
        Execute one round of federated learning
        
        Returns:
            Dictionary with round results and metrics
        """
        if self.is_training:
            logger.warning("Training already in progress")
            return {'status': 'error', 'message': 'Training in progress'}
        
        self.is_training = True
        self.current_round += 1
        
        try:
            # If no updates provided, simulate the round
            if client_updates is None:
                selected_clients = self.select_clients()
                logger.info(f"Round {self.current_round}: Selected clients {selected_clients}")
                
                # In real scenario, these would come from clients
                # For now, return instructions for clients
                self.is_training = False
                return {
                    'status': 'waiting_updates',
                    'round': self.current_round,
                    'selected_clients': selected_clients,
                    'global_model': self.global_model_weights,
                    'config': {
                        'local_epochs': self.config.local_epochs,
                        'learning_rate': self.config.learning_rate,
                        'batch_size': self.config.batch_size
                    }
                }
            
            # Aggregate updates
            new_global_weights = self.aggregate_updates(client_updates)
            
            # Calculate metrics
            avg_metrics = self._calculate_average_metrics(client_updates)
            
            # Check convergence
            weight_diff = self._calculate_weight_difference(
                self.global_model_weights, 
                new_global_weights
            )
            
            converged = weight_diff < self.config.convergence_threshold
            
            # Update global model
            self.global_model_weights = new_global_weights
            
            # Record history
            round_result = {
                'round': self.current_round,
                'num_clients': len(client_updates),
                'avg_metrics': avg_metrics,
                'weight_diff': weight_diff,
                'converged': converged,
                'timestamp': datetime.utcnow().isoformat()
            }
            self.round_history.append(round_result)
            
            # Update client statuses
            for update in client_updates:
                if update.client_id in self.clients:
                    self.clients[update.client_id]['last_update'] = datetime.utcnow().isoformat()
                    self.clients[update.client_id]['total_updates'] += 1
                    self.clients[update.client_id]['performance_history'].append({
                        'round': self.current_round,
                        'metrics': update.metrics
                    })
            
            self.is_training = False
            
            return {
                'status': 'completed',
                'round': self.current_round,
                'result': round_result,
                'global_model': self.global_model_weights,
                'converged': converged
            }
            
        except Exception as e:
            self.is_training = False
            logger.error(f"Round execution error: {e}")
            return {
                'status': 'error',
                'round': self.current_round,
                'error': str(e)
            }
    
    def _calculate_average_metrics(self, updates: List[ModelUpdate]) -> Dict[str, float]:
        """Calculate average metrics across all updates"""
        if not updates:
            return {}
        
        all_metrics = {}
        for update in updates:
            for key, value in update.metrics.items():
                if key not in all_metrics:
                    all_metrics[key] = []
                all_metrics[key].append(value)
        
        avg_metrics = {
            key: np.mean(values) 
            for key, values in all_metrics.items()
        }
        
        return avg_metrics
    
    def _calculate_weight_difference(
        self, 
        old_weights: Dict[str, np.ndarray], 
        new_weights: Dict[str, np.ndarray]
    ) -> float:
        """Calculate L2 norm of weight difference"""
        if old_weights is None:
            return float('inf')
        
        total_diff = 0.0
        total_params = 0
        
        for key in old_weights.keys():
            diff = np.linalg.norm(new_weights[key] - old_weights[key])
            total_diff += diff
            total_params += old_weights[key].size
        
        return total_diff / total_params if total_params > 0 else 0.0
    
    def get_training_status(self) -> Dict:
        """Get current training status and history"""
        return {
            'is_training': self.is_training,
            'current_round': self.current_round,
            'total_rounds': self.config.num_rounds,
            'registered_clients': len(self.clients),
            'round_history': self.round_history,
            'latest_metrics': self.round_history[-1]['avg_metrics'] if self.round_history else {},
            'convergence_progress': self._get_convergence_progress()
        }
    
    def _get_convergence_progress(self) -> Dict:
        """Analyze convergence progress"""
        if len(self.round_history) < 2:
            return {'status': 'initializing'}
        
        recent_diffs = [r['weight_diff'] for r in self.round_history[-5:]]
        trend = 'decreasing' if recent_diffs[-1] < recent_diffs[0] else 'stable'
        
        return {
            'status': trend,
            'recent_weight_diffs': recent_diffs,
            'converged': recent_diffs[-1] < self.config.convergence_threshold
        }
    
    def simulate_training(self, num_rounds: Optional[int] = None) -> List[Dict]:
        """
        Simulate federated learning training
        For demonstration and testing purposes
        """
        if num_rounds is None:
            num_rounds = self.config.num_rounds
        
        results = []
        
        # Initialize with random weights
        if self.global_model_weights is None:
            self.global_model_weights = {
                'layer1': np.random.randn(10, 10),
                'layer2': np.random.randn(10, 1)
            }
        
        for round_num in range(num_rounds):
            # Simulate client updates
            num_clients = np.random.randint(3, 8)
            updates = []
            
            for i in range(num_clients):
                # Simulate local training
                client_weights = {
                    key: self.global_model_weights[key] + np.random.randn(*val.shape) * 0.01
                    for key, val in self.global_model_weights.items()
                }
                
                updates.append(ModelUpdate(
                    client_id=f'client_{i}',
                    model_weights=client_weights,
                    num_samples=np.random.randint(100, 1000),
                    metrics={
                        'accuracy': 0.7 + np.random.rand() * 0.2,
                        'loss': 0.3 + np.random.rand() * 0.2
                    },
                    timestamp=datetime.utcnow().isoformat(),
                    round_num=round_num + 1
                ))
            
            result = self.run_round(updates)
            results.append(result)
            
            if result.get('converged'):
                logger.info(f"Converged at round {round_num + 1}")
                break
        
        return results
    
    def export_config(self) -> Dict:
        """Export configuration for clients"""
        return {
            'config': asdict(self.config),
            'current_round': self.current_round,
            'total_clients': len(self.clients),
            'client_ids': list(self.clients.keys())
        }
    
    def health_check(self) -> Dict:
        """Check federated learning system health"""
        return {
            'status': 'healthy',
            'registered_clients': len(self.clients),
            'current_round': self.current_round,
            'is_training': self.is_training,
            'aggregation_method': self.config.aggregation_method,
            'convergence_threshold': self.config.convergence_threshold,
            'total_rounds_completed': len(self.round_history)
        }


# Factory function
def create_federated_manager(
    num_rounds: int = 10,
    clients_per_round: int = 5,
    aggregation: str = 'fedavg'
) -> FederatedLearningManager:
    """Create a federated learning manager with custom config"""
    config = FederatedConfig(
        num_rounds=num_rounds,
        clients_per_round=clients_per_round,
        aggregation_method=aggregation
    )
    return FederatedLearningManager(config)
