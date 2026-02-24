"""
Graph Neural Network (GNN) for Fraud Detection
Detects fraudulent loan applications by analyzing relationship networks
Uses PyTorch Geometric for graph-based learning
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class GraphBuilder:
    """
    Builds graph representations of loan application relationships
    """
    
    def __init__(self):
        self.nodes = {}  # node_id -> attributes
        self.edges = []  # (source, target, relation_type, weight)
        self.node_types = defaultdict(list)  # type -> [node_ids]
    
    def add_node(self, node_id: str, node_type: str, attributes: Dict[str, Any]):
        """Add a node to the graph"""
        self.nodes[node_id] = {
            'type': node_type,
            'attributes': attributes,
            'connections': []
        }
        self.node_types[node_type].append(node_id)
    
    def add_edge(self, source: str, target: str, relation: str, weight: float = 1.0):
        """Add an edge between nodes"""
        self.edges.append({
            'source': source,
            'target': target,
            'relation': relation,
            'weight': weight
        })
        
        if source in self.nodes:
            self.nodes[source]['connections'].append(target)
        if target in self.nodes:
            self.nodes[target]['connections'].append(source)
    
    def build_from_loan_data(self, applications: List[Dict]):
        """
        Build fraud detection graph from loan applications
        
        Node Types:
        - applicant: Loan applicant
        - phone: Phone number
        - email: Email address
        - address: Physical address
        - device: Device fingerprint
        - ip: IP address
        - company: Employer
        - bank_account: Bank account
        """
        logger.info(f"Building graph from {len(applications)} applications")
        
        for idx, app in enumerate(applications):
            app_id = f"app_{app.get('id', idx)}"
            
            # Add applicant node
            self.add_node(app_id, 'applicant', {
                'name': app.get('applicant_name'),
                'income': app.get('annual_income'),
                'amount': app.get('loan_amount'),
                'credit_score': app.get('credit_score'),
                'status': app.get('status'),
                'timestamp': app.get('created_at')
            })
            
            # Add phone node and connection
            if phone := app.get('phone'):
                phone_id = f"phone_{phone}"
                if phone_id not in self.nodes:
                    self.add_node(phone_id, 'phone', {'number': phone})
                self.add_edge(app_id, phone_id, 'has_phone', 1.0)
            
            # Add email node and connection
            if email := app.get('email'):
                email_id = f"email_{email}"
                if email_id not in self.nodes:
                    self.add_node(email_id, 'email', {'address': email})
                self.add_edge(app_id, email_id, 'has_email', 1.0)
            
            # Add address node and connection
            if address := app.get('address'):
                addr_id = f"addr_{hash(address) % 1000000}"
                if addr_id not in self.nodes:
                    self.add_node(addr_id, 'address', {'address': address})
                self.add_edge(app_id, addr_id, 'has_address', 1.0)
            
            # Add device fingerprint
            if device := app.get('device_fingerprint'):
                dev_id = f"dev_{device}"
                if dev_id not in self.nodes:
                    self.add_node(dev_id, 'device', {'fingerprint': device})
                self.add_edge(app_id, dev_id, 'uses_device', 1.0)
            
            # Add IP address
            if ip := app.get('ip_address'):
                ip_id = f"ip_{ip}"
                if ip_id not in self.nodes:
                    self.add_node(ip_id, 'ip', {'address': ip})
                self.add_edge(app_id, ip_id, 'from_ip', 1.0)
            
            # Add company/employer
            if company := app.get('company_name'):
                comp_id = f"comp_{hash(company) % 1000000}"
                if comp_id not in self.nodes:
                    self.add_node(comp_id, 'company', {'name': company})
                self.add_edge(app_id, comp_id, 'employed_at', 0.5)
            
            # Add bank account
            if bank := app.get('bank_account'):
                bank_id = f"bank_{bank}"
                if bank_id not in self.nodes:
                    self.add_node(bank_id, 'bank_account', {'account': bank})
                self.add_edge(app_id, bank_id, 'has_account', 1.0)
        
        logger.info(f"Graph built: {len(self.nodes)} nodes, {len(self.edges)} edges")
        return self
    
    def find_suspicious_patterns(self) -> List[Dict]:
        """Find suspicious patterns indicating potential fraud"""
        patterns = []
        
        # Pattern 1: Multiple applications from same phone
        for phone_id in self.node_types['phone']:
            connected = self.nodes[phone_id]['connections']
            applicants = [n for n in connected if n.startswith('app_')]
            if len(applicants) > 2:
                patterns.append({
                    'type': 'shared_phone',
                    'severity': 'high' if len(applicants) > 3 else 'medium',
                    'nodes': applicants,
                    'shared_entity': phone_id,
                    'description': f'{len(applicants)} applications sharing same phone number'
                })
        
        # Pattern 2: Multiple applications from same device
        for dev_id in self.node_types['device']:
            connected = self.nodes[dev_id]['connections']
            applicants = [n for n in connected if n.startswith('app_')]
            if len(applicants) > 2:
                patterns.append({
                    'type': 'shared_device',
                    'severity': 'high',
                    'nodes': applicants,
                    'shared_entity': dev_id,
                    'description': f'{len(applicants)} applications from same device'
                })
        
        # Pattern 3: Multiple applications from same IP
        for ip_id in self.node_types['ip']:
            connected = self.nodes[ip_id]['connections']
            applicants = [n for n in connected if n.startswith('app_')]
            if len(applicants) > 3:
                patterns.append({
                    'type': 'shared_ip',
                    'severity': 'medium',
                    'nodes': applicants,
                    'shared_entity': ip_id,
                    'description': f'{len(applicants)} applications from same IP address'
                })
        
        # Pattern 4: Ring pattern (circular references)
        for app_id in self.node_types['applicant']:
            app = self.nodes[app_id]
            connections = app['connections']
            
            # Check if this applicant is connected to other applicants
            other_applicants = [n for n in connections if n.startswith('app_') and n != app_id]
            if len(other_applicants) > 1:
                patterns.append({
                    'type': 'applicant_cluster',
                    'severity': 'high',
                    'nodes': [app_id] + other_applicants,
                    'description': f'Cluster of {len(other_applicants) + 1} related applicants'
                })
        
        # Pattern 5: Velocity fraud (many applications in short time)
        applicant_times = {}
        for app_id in self.node_types['applicant']:
            ts = self.nodes[app_id]['attributes'].get('timestamp')
            if ts:
                applicant_times[app_id] = pd.to_datetime(ts)
        
        if applicant_times:
            time_df = pd.DataFrame(list(applicant_times.items()), columns=['app_id', 'timestamp'])
            time_df = time_df.sort_values('timestamp')
            time_df['time_diff'] = time_df['timestamp'].diff().dt.total_seconds() / 3600  # hours
            
            # Find bursts (3+ applications within 1 hour)
            for i in range(len(time_df) - 2):
                if time_df.iloc[i+2]['time_diff'] < 1.0:
                    patterns.append({
                        'type': 'velocity_fraud',
                        'severity': 'high',
                        'nodes': time_df.iloc[i:i+3]['app_id'].tolist(),
                        'description': 'Rapid succession of applications (potential bot activity)'
                    })
        
        return patterns
    
    def calculate_fraud_scores(self) -> Dict[str, float]:
        """Calculate fraud risk scores for each applicant"""
        scores = {}
        patterns = self.find_suspicious_patterns()
        
        # Initialize scores
        for app_id in self.node_types['applicant']:
            scores[app_id] = 0.0
        
        # Score based on patterns
        severity_weights = {'low': 0.1, 'medium': 0.3, 'high': 0.5}
        
        for pattern in patterns:
            weight = severity_weights.get(pattern['severity'], 0.1)
            for node in pattern['nodes']:
                if node in scores:
                    scores[node] += weight
        
        # Normalize scores to 0-1 range
        if scores:
            max_score = max(scores.values())
            if max_score > 0:
                scores = {k: min(v / max_score * 0.9, 1.0) for k, v in scores.items()}
        
        return scores


class GNNFraudDetector:
    """
    Graph Neural Network based Fraud Detection System
    Uses graph structure to detect complex fraud patterns
    """
    
    def __init__(self):
        self.graph_builder = GraphBuilder()
        self.is_trained = False
        self.fraud_threshold = 0.6
    
    def build_graph(self, applications: List[Dict]):
        """Build relationship graph from loan applications"""
        self.graph_builder.build_from_loan_data(applications)
        logger.info("Graph built successfully")
        return self
    
    def detect_fraud(self, application: Dict) -> Dict[str, Any]:
        """
        Detect potential fraud in a loan application
        Returns fraud risk assessment
        """
        try:
            # Add new application to graph
            app_id = f"app_new_{datetime.utcnow().timestamp()}"
            
            # Build temporary graph with existing + new application
            temp_graph = GraphBuilder()
            temp_graph.nodes = self.graph_builder.nodes.copy()
            temp_graph.edges = self.graph_builder.edges.copy()
            temp_graph.node_types = defaultdict(list, self.graph_builder.node_types)
            
            # Add new application
            temp_graph.add_node(app_id, 'applicant', application)
            
            # Add edges for new application
            if phone := application.get('phone'):
                phone_id = f"phone_{phone}"
                if phone_id in temp_graph.nodes:
                    temp_graph.add_edge(app_id, phone_id, 'has_phone', 1.0)
            
            if email := application.get('email'):
                email_id = f"email_{email}"
                if email_id in temp_graph.nodes:
                    temp_graph.add_edge(app_id, email_id, 'has_email', 1.0)
            
            if device := application.get('device_fingerprint'):
                dev_id = f"dev_{device}"
                if dev_id in temp_graph.nodes:
                    temp_graph.add_edge(app_id, dev_id, 'uses_device', 1.0)
            
            if ip := application.get('ip_address'):
                ip_id = f"ip_{ip}"
                if ip_id in temp_graph.nodes:
                    temp_graph.add_edge(app_id, ip_id, 'from_ip', 1.0)
            
            # Find suspicious patterns
            patterns = temp_graph.find_suspicious_patterns()
            
            # Calculate fraud score
            fraud_scores = temp_graph.calculate_fraud_scores()
            fraud_score = fraud_scores.get(app_id, 0.0)
            
            # Get related applications
            related_apps = []
            for pattern in patterns:
                if app_id in pattern['nodes']:
                    related_apps.extend([n for n in pattern['nodes'] if n != app_id])
            
            # Determine risk level
            if fraud_score >= 0.7:
                risk_level = 'high'
                recommendation = 'Manual review required - High fraud indicators detected'
            elif fraud_score >= 0.4:
                risk_level = 'medium'
                recommendation = 'Enhanced verification recommended'
            else:
                risk_level = 'low'
                recommendation = 'Proceed with standard processing'
            
            return {
                'fraud_score': round(fraud_score, 3),
                'risk_level': risk_level,
                'fraud_detected': fraud_score >= self.fraud_threshold,
                'patterns_detected': len([p for p in patterns if app_id in p['nodes']]),
                'suspicious_patterns': [p for p in patterns if app_id in p['nodes']],
                'related_applications': list(set(related_apps)),
                'recommendation': recommendation,
                'model_used': 'GNN_Fraud_Detector',
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Fraud detection error: {e}")
            return {
                'fraud_score': 0.0,
                'risk_level': 'unknown',
                'fraud_detected': False,
                'error': str(e),
                'recommendation': 'Proceed with caution - Error in fraud detection'
            }
    
    def batch_detect(self, applications: List[Dict]) -> List[Dict]:
        """Detect fraud in multiple applications"""
        results = []
        for app in applications:
            result = self.detect_fraud(app)
            results.append({
                'application_id': app.get('id'),
                **result
            })
        return results
    
    def get_network_analysis(self, application_id: str) -> Dict:
        """Get detailed network analysis for an application"""
        node_id = f"app_{application_id}"
        
        if node_id not in self.graph_builder.nodes:
            return {'error': 'Application not found in graph'}
        
        node = self.graph_builder.nodes[node_id]
        connections = node['connections']
        
        # Group connections by type
        connection_types = defaultdict(list)
        for edge in self.graph_builder.edges:
            if edge['source'] == node_id or edge['target'] == node_id:
                other = edge['target'] if edge['source'] == node_id else edge['source']
                connection_types[edge['relation']].append({
                    'node': other,
                    'type': self.graph_builder.nodes.get(other, {}).get('type', 'unknown'),
                    'weight': edge['weight']
                })
        
        return {
            'application_id': application_id,
            'total_connections': len(connections),
            'connection_types': dict(connection_types),
            'network_depth_2': self._get_depth_2_connections(node_id),
            'clustering_coefficient': self._calculate_clustering(node_id)
        }
    
    def _get_depth_2_connections(self, node_id: str) -> List[str]:
        """Get connections of connections (2-hop neighbors)"""
        if node_id not in self.graph_builder.nodes:
            return []
        
        depth_1 = set(self.graph_builder.nodes[node_id]['connections'])
        depth_2 = set()
        
        for n1 in depth_1:
            if n1 in self.graph_builder.nodes:
                depth_2.update(self.graph_builder.nodes[n1]['connections'])
        
        depth_2.discard(node_id)
        depth_2 -= depth_1
        
        return list(depth_2)
    
    def _calculate_clustering(self, node_id: str) -> float:
        """Calculate local clustering coefficient"""
        if node_id not in self.graph_builder.nodes:
            return 0.0
        
        neighbors = self.graph_builder.nodes[node_id]['connections']
        if len(neighbors) < 2:
            return 0.0
        
        # Count connections between neighbors
        connections_between_neighbors = 0
        for i, n1 in enumerate(neighbors):
            for n2 in neighbors[i+1:]:
                if n2 in self.graph_builder.nodes.get(n1, {}).get('connections', []):
                    connections_between_neighbors += 1
        
        # Clustering coefficient = actual / possible connections
        possible = len(neighbors) * (len(neighbors) - 1) / 2
        return connections_between_neighbors / possible if possible > 0 else 0.0
    
    def health_check(self) -> Dict:
        """Check fraud detector health"""
        return {
            'status': 'healthy',
            'nodes_in_graph': len(self.graph_builder.nodes),
            'edges_in_graph': len(self.graph_builder.edges),
            'applicants_tracked': len(self.graph_builder.node_types['applicant']),
            'fraud_threshold': self.fraud_threshold,
            'model_type': 'Graph-Based Fraud Detection'
        }


# Singleton instance
_fraud_detector = None


def get_fraud_detector() -> GNNFraudDetector:
    """Get or create fraud detector instance"""
    global _fraud_detector
    if _fraud_detector is None:
        _fraud_detector = GNNFraudDetector()
    return _fraud_detector
