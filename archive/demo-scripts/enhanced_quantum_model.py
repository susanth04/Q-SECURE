# Q-Secure Enhanced Quantum Model with Security & Robustness
import numpy as np
import pandas as pd
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import json

# Import security utilities
try:
    from security_utils import (
        SecurityValidator, SecurityMonitor, SecurityLevel,
        secure_transaction_evaluation, ValidationError, SecurityViolation
    )
    from enhanced_config import (
        QUANTUM_ENCRYPTION_ENABLED, QUANTUM_CIRCUIT_MAX_DEPTH, QUANTUM_NOISE_SIMULATION,
        SecurityConfig
    )
    SECURITY_AVAILABLE = True
except ImportError:
    SECURITY_AVAILABLE = False

# Enhanced Qiskit imports with security validation
try:
    from qiskit import QuantumCircuit, transpile
    from qiskit_machine_learning.kernels import FidelityQuantumKernel
    from qiskit.circuit.library import ZZFeatureMap, PauliFeatureMap
    from qiskit_aer import AerSimulator
    from qiskit.providers.aer.noise import NoiseModel, depolarizing_error
    from sklearn.svm import SVC
    QISKIT_AVAILABLE = True
    print("✅ Qiskit successfully imported for Enhanced Quantum Deep Scan")
except ImportError as e:
    print(f"⚠ Qiskit not available: {e}")
    print("🔄 Enhanced Quantum Deep Scan will use classical fallback")
    QISKIT_AVAILABLE = False

# Enhanced logging
logger = logging.getLogger('Q-Secure-Quantum')

class QuantumSecurityError(Exception):
    """Exception for quantum security violations"""
    pass

class EnhancedQuantumDeepScanModel:
    """Enhanced Quantum Deep Scan with security, robustness and monitoring"""
    
    def __init__(self, feature_dim: int = 2, reps: int = 2):
        self.model_id = self._generate_model_id()
        self.feature_dim = min(feature_dim, 4)  # Security limit
        self.reps = min(reps, 3)  # Prevent excessive circuit depth
        self.quantum_kernel = None
        self.svm_model = None
        self.is_trained = False
        
        # Security and monitoring
        self.creation_timestamp = datetime.now()
        self.circuit_hash = None
        self.execution_count = 0
        self.max_executions = 10000  # Rate limiting
        self.security_monitor = SecurityMonitor() if SECURITY_AVAILABLE else None
        
        # Performance monitoring
        self.performance_history = []
        self.error_count = 0
        self.last_health_check = None
        
        # Noise simulation for robustness testing
        self.noise_model = None
        if QISKIT_AVAILABLE and QUANTUM_NOISE_SIMULATION:
            self._initialize_noise_model()
        
        if QISKIT_AVAILABLE:
            self._initialize_quantum_components()
        
        logger.info(f"Enhanced Quantum Model initialized: {self.model_id}")
    
    def _generate_model_id(self) -> str:
        """Generate unique quantum model identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = hashlib.md5(str(np.random.random()).encode()).hexdigest()[:8]
        return f"quantum_model_{timestamp}_{random_suffix}"
    
    def _initialize_noise_model(self):
        """Initialize quantum noise model for robustness testing"""
        try:
            self.noise_model = NoiseModel()
            # Add depolarizing error to all single qubit gates
            error_1 = depolarizing_error(0.001, 1)  # 0.1% error rate
            error_2 = depolarizing_error(0.01, 2)   # 1% error rate for 2-qubit gates
            
            self.noise_model.add_all_qubit_quantum_error(error_1, ['u1', 'u2', 'u3'])
            self.noise_model.add_all_qubit_quantum_error(error_2, ['cx'])
            
            logger.info("Quantum noise model initialized for robustness testing")
        except Exception as e:
            logger.warning(f"Failed to initialize noise model: {e}")
            self.noise_model = None
    
    def _initialize_quantum_components(self):
        """Initialize quantum components with enhanced security"""
        try:
            # Validate circuit parameters
            if self.feature_dim > QUANTUM_CIRCUIT_MAX_DEPTH if SECURITY_AVAILABLE else 4:
                raise QuantumSecurityError("Feature dimension exceeds security limit")
            
            # Create secure feature map
            feature_map = self._create_secure_feature_map()
            
            # Create quantum simulator with security settings
            simulator = AerSimulator()
            if self.noise_model:
                simulator.set_options(noise_model=self.noise_model)
            
            # Initialize quantum kernel
            self.quantum_kernel = FidelityQuantumKernel(
                feature_map=feature_map,
                backend=simulator
            )
            
            # Compute circuit hash for integrity verification
            self.circuit_hash = self._compute_circuit_hash(feature_map)
            
            logger.info(f"🔬 Enhanced quantum kernel initialized - Hash: {self.circuit_hash[:16]}...")
            
        except Exception as e:
            logger.error(f"Quantum component initialization failed: {e}")
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "QUANTUM_INIT_FAILURE",
                    SecurityLevel.HIGH,
                    details={"error": str(e), "model_id": self.model_id}
                )
            global QISKIT_AVAILABLE
            QISKIT_AVAILABLE = False
    
    def _create_secure_feature_map(self) -> Any:
        """Create quantum feature map with security considerations"""
        try:
            # Use ZZFeatureMap for better entanglement and security
            if self.feature_dim == 2:
                feature_map = ZZFeatureMap(
                    feature_dimension=self.feature_dim,
                    reps=self.reps,
                    entanglement='linear',
                    insert_barriers=True  # For better circuit isolation
                )
            else:
                # For higher dimensions, use PauliFeatureMap for better security
                feature_map = PauliFeatureMap(
                    feature_dimension=self.feature_dim,
                    reps=self.reps,
                    paulis=['Z', 'ZZ'],
                    entanglement='full'
                )
            
            # Validate circuit depth
            qc = feature_map.bind_parameters([0.5] * self.feature_dim)
            if qc.depth() > QUANTUM_CIRCUIT_MAX_DEPTH if SECURITY_AVAILABLE else 20:
                raise QuantumSecurityError("Circuit depth exceeds security limit")
            
            return feature_map
            
        except Exception as e:
            logger.error(f"Feature map creation failed: {e}")
            raise
    
    def _compute_circuit_hash(self, feature_map) -> str:
        """Compute hash of quantum circuit for integrity verification"""
        try:
            # Create a deterministic representation of the circuit
            qc = feature_map.bind_parameters([0.5] * self.feature_dim)
            circuit_data = {
                'gates': str(qc.data),
                'num_qubits': qc.num_qubits,
                'depth': qc.depth(),
                'feature_dim': self.feature_dim,
                'reps': self.reps
            }
            circuit_string = json.dumps(circuit_data, sort_keys=True)
            return hashlib.sha256(circuit_string.encode()).hexdigest()
        except Exception as e:
            logger.warning(f"Circuit hash computation failed: {e}")
            return "unknown"
    
    def _validate_quantum_integrity(self) -> bool:
        """Validate quantum circuit integrity"""
        try:
            if not QISKIT_AVAILABLE or not self.quantum_kernel:
                return True  # Skip validation if quantum not available
            
            # Re-compute circuit hash and compare
            current_hash = self._compute_circuit_hash(self.quantum_kernel.feature_map)
            if self.circuit_hash and current_hash != self.circuit_hash:
                raise QuantumSecurityError("Quantum circuit hash mismatch - potential tampering")
            
            # Check execution count limits
            if self.execution_count > self.max_executions:
                raise QuantumSecurityError("Quantum execution limit exceeded")
            
            self.last_health_check = datetime.now()
            return True
            
        except Exception as e:
            logger.error(f"Quantum integrity validation failed: {e}")
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "QUANTUM_INTEGRITY_FAILURE",
                    SecurityLevel.CRITICAL,
                    details={"error": str(e), "model_id": self.model_id}
                )
            return False
    
    def _prepare_quantum_features(self, transaction_data: Dict[str, Any], 
                                 user_history: List[Dict[str, Any]]) -> np.ndarray:
        """Enhanced quantum feature preparation with validation"""
        
        try:
            # Input validation
            if SECURITY_AVAILABLE:
                validator = SecurityValidator()
                if isinstance(transaction_data, dict):
                    transaction_data = validator.validate_transaction_data(transaction_data)
                
                if user_history:
                    user_history = validator.validate_user_history(user_history)
            
            # Extract and validate transaction features
            if isinstance(transaction_data, dict):
                amount = float(transaction_data.get('Amount', transaction_data.get('amount', 0)))
                category = transaction_data.get('Category', transaction_data.get('category', 'Unknown'))
            else:
                amount = float(transaction_data.get('Amount', 0))
                category = transaction_data.get('Category', 'Unknown')
            
            # Security checks
            if amount < 0:
                raise ValidationError("Negative transaction amount")
            
            if amount > (SecurityConfig.MAX_REQUESTS_PER_MINUTE * 1000 if SECURITY_AVAILABLE else 1000000):
                raise SecurityViolation("Transaction amount exceeds security limit")
            
            # Feature 1: Normalized amount (log scale with bounds)
            normalized_amount = min(1.0, max(0.0, np.log10(max(1, amount)) / 6))
            
            # Feature 2: Enhanced behavioral score
            behavioral_score = self._calculate_enhanced_behavioral_deviation(category, user_history)
            
            # Additional features for higher-dimensional quantum space
            if self.feature_dim > 2:
                # Feature 3: Temporal pattern (hour-based)
                hour_score = self._extract_temporal_features(transaction_data)
                
                if self.feature_dim > 3:
                    # Feature 4: Amount pattern deviation
                    amount_pattern_score = self._calculate_amount_pattern_deviation(amount, user_history)
                    features = np.array([normalized_amount, behavioral_score, hour_score, amount_pattern_score])
                else:
                    features = np.array([normalized_amount, behavioral_score, hour_score])
            else:
                features = np.array([normalized_amount, behavioral_score])
            
            # Validate feature bounds for quantum processing
            features = np.clip(features, 0.0, 1.0)
            
            return features[:self.feature_dim]
            
        except Exception as e:
            logger.error(f"Quantum feature preparation failed: {e}")
            # Return safe default features
            return np.array([0.5] * self.feature_dim)
    
    def _calculate_enhanced_behavioral_deviation(self, category: str, 
                                               user_history: List[Dict[str, Any]]) -> float:
        """Enhanced behavioral deviation calculation with temporal weighting"""
        
        try:
            if not user_history or len(user_history) == 0:
                return 0.8  # High uncertainty for new users
            
            # Extract categories with temporal weighting
            categories_with_weights = []
            total_weight = 0
            
            for i, transaction in enumerate(user_history):
                hist_category = transaction.get('Category', transaction.get('category', 'Unknown'))
                
                # Weight recent transactions more heavily (exponential decay)
                weight = (0.95 ** (len(user_history) - i - 1))
                categories_with_weights.append((hist_category, weight))
                total_weight += weight
            
            # Calculate weighted category frequency
            category_weight = sum(weight for cat, weight in categories_with_weights if cat == category)
            weighted_frequency = category_weight / total_weight if total_weight > 0 else 0
            
            # Enhanced deviation scoring
            if weighted_frequency == 0:
                return 0.95  # Never seen this category
            elif weighted_frequency < 0.05:  # Less than 5% weighted frequency
                return 0.8
            elif weighted_frequency < 0.15:  # Less than 15% weighted frequency
                return 0.5
            elif weighted_frequency < 0.3:   # Less than 30% weighted frequency
                return 0.2
            else:
                return 0.05  # Very common category
                
        except Exception as e:
            logger.warning(f"Behavioral deviation calculation failed: {e}")
            return 0.5  # Safe default
    
    def _extract_temporal_features(self, transaction_data: Dict[str, Any]) -> float:
        """Extract temporal pattern features"""
        try:
            # Try to extract hour from transaction
            hour = 12  # Default
            
            if 'hour' in transaction_data:
                hour = int(transaction_data['hour'])
            elif 'Date' in transaction_data:
                date_str = transaction_data['Date']
                try:
                    parsed_date = pd.to_datetime(date_str)
                    hour = parsed_date.hour
                except:
                    pass
            
            # Convert hour to risk score (late night = higher risk)
            if 0 <= hour <= 6:  # Very late/early
                return 0.8
            elif 7 <= hour <= 9:  # Early morning
                return 0.3
            elif 10 <= hour <= 17:  # Business hours
                return 0.1
            elif 18 <= hour <= 21:  # Evening
                return 0.2
            else:  # Late night (22-23)
                return 0.6
                
        except Exception as e:
            logger.warning(f"Temporal feature extraction failed: {e}")
            return 0.3  # Safe default
    
    def _calculate_amount_pattern_deviation(self, amount: float, 
                                          user_history: List[Dict[str, Any]]) -> float:
        """Calculate amount pattern deviation"""
        try:
            if not user_history:
                return 0.7  # High uncertainty for new users
            
            # Extract amounts from history
            historical_amounts = []
            for transaction in user_history:
                try:
                    hist_amount = float(transaction.get('Amount', transaction.get('amount', 0)))
                    if hist_amount > 0:
                        historical_amounts.append(hist_amount)
                except:
                    continue
            
            if not historical_amounts:
                return 0.7
            
            # Calculate statistical measures
            mean_amount = np.mean(historical_amounts)
            std_amount = np.std(historical_amounts)
            
            if std_amount == 0:
                # All amounts are the same
                deviation = 1.0 if amount != mean_amount else 0.1
            else:
                # Z-score based deviation
                z_score = abs(amount - mean_amount) / std_amount
                deviation = min(1.0, z_score / 3.0)  # Normalize to [0,1]
            
            return deviation
            
        except Exception as e:
            logger.warning(f"Amount pattern calculation failed: {e}")
            return 0.5
    
    @secure_transaction_evaluation
    def get_quantum_deep_scan_score(self, new_transaction: Dict[str, Any], 
                                   user_transaction_history: List[Dict[str, Any]]) -> float:
        """Enhanced Quantum Deep Scan with security validation"""
        
        start_time = datetime.now()
        
        # Validate quantum system integrity
        if not self._validate_quantum_integrity():
            logger.warning("Quantum integrity validation failed, using classical fallback")
            return self._enhanced_classical_fallback_scan(new_transaction, user_transaction_history)
        
        if not QISKIT_AVAILABLE:
            return self._enhanced_classical_fallback_scan(new_transaction, user_transaction_history)
        
        try:
            logger.info("🔬 Initiating Enhanced Quantum Deep Scan...")
            
            # Prepare quantum features with validation
            quantum_features = self._prepare_quantum_features(new_transaction, user_transaction_history)
            
            # Increment execution counter
            self.execution_count += 1
            
            # Choose quantum analysis method
            if self.is_trained and self.svm_model:
                score = self._quantum_svm_prediction(quantum_features)
            else:
                score = self._quantum_similarity_scoring(quantum_features, user_transaction_history)
            
            # Performance monitoring
            execution_time = (datetime.now() - start_time).total_seconds()
            self.performance_history.append({
                'timestamp': start_time.isoformat(),
                'execution_time': execution_time,
                'score': score,
                'features': quantum_features.tolist()
            })
            
            # Keep only recent performance data
            if len(self.performance_history) > 1000:
                self.performance_history = self.performance_history[-1000:]
            
            logger.info(f"🔬 Quantum Deep Scan completed: {score:.3f} (took {execution_time:.3f}s)")
            
            # Security monitoring
            if score > 0.9 and self.security_monitor:
                self.security_monitor.log_security_event(
                    "EXTREME_QUANTUM_ANOMALY",
                    SecurityLevel.HIGH,
                    details={
                        "score": score,
                        "model_id": self.model_id,
                        "execution_time": execution_time
                    }
                )
            
            return float(score)
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"Enhanced Quantum Deep Scan failed: {e}")
            
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "QUANTUM_SCAN_FAILURE",
                    SecurityLevel.MEDIUM,
                    details={"error": str(e), "model_id": self.model_id}
                )
            
            return self._enhanced_classical_fallback_scan(new_transaction, user_transaction_history)
    
    def _quantum_svm_prediction(self, quantum_features: np.ndarray) -> float:
        """Quantum SVM prediction with error handling"""
        try:
            prediction = self.svm_model.predict([quantum_features])
            decision_function = self.svm_model.decision_function([quantum_features])
            
            # Convert to probability-like score
            anomaly_score = 1 / (1 + np.exp(-decision_function[0]))
            return float(anomaly_score)
            
        except Exception as e:
            logger.error(f"Quantum SVM prediction failed: {e}")
            raise
    
    def _quantum_similarity_scoring(self, quantum_features: np.ndarray, 
                                   user_history: List[Dict[str, Any]]) -> float:
        """Enhanced quantum similarity scoring"""
        try:
            if not user_history or len(user_history) == 0:
                return 0.7  # High uncertainty for new users
            
            # Sample recent transactions for comparison (limit for performance)
            recent_count = min(8, len(user_history))
            recent_transactions = user_history[-recent_count:] if isinstance(user_history, list) else user_history.tail(recent_count)
            
            # Prepare features for recent transactions
            historical_features = []
            for hist_transaction in (recent_transactions if isinstance(recent_transactions, list) 
                                   else recent_transactions.to_dict('records')):
                try:
                    hist_features = self._prepare_quantum_features(hist_transaction, [])
                    historical_features.append(hist_features)
                except Exception as e:
                    logger.warning(f"Failed to prepare historical features: {e}")
                    continue
            
            if len(historical_features) == 0:
                return 0.7
            
            # Calculate quantum kernel similarities with error handling
            similarities = []
            for hist_features in historical_features:
                try:
                    # Create quantum feature vectors
                    X = np.array([quantum_features, hist_features])
                    
                    # Compute quantum kernel matrix with timeout protection
                    kernel_matrix = self.quantum_kernel.evaluate(X)
                    similarity = kernel_matrix[0, 1]  # Cross-similarity
                    
                    # Validate similarity value
                    if np.isfinite(similarity) and 0 <= similarity <= 1:
                        similarities.append(similarity)
                    else:
                        logger.warning(f"Invalid similarity value: {similarity}")
                        
                except Exception as e:
                    logger.warning(f"Quantum kernel evaluation failed: {e}")
                    continue
            
            if len(similarities) == 0:
                logger.warning("No valid quantum similarities computed")
                return 0.6  # Medium risk default
            
            # Enhanced similarity analysis
            avg_similarity = np.mean(similarities)
            min_similarity = np.min(similarities)
            std_similarity = np.std(similarities) if len(similarities) > 1 else 0
            
            # Convert similarity to anomaly score with multiple factors
            base_anomaly = 1 - avg_similarity
            consistency_penalty = std_similarity * 0.3  # Penalize inconsistent patterns
            min_similarity_bonus = (1 - min_similarity) * 0.2  # Consider worst case
            
            final_anomaly = base_anomaly + consistency_penalty + min_similarity_bonus
            final_anomaly = min(1.0, max(0.0, final_anomaly))
            
            logger.info(f"🔬 Quantum similarity analysis: avg={avg_similarity:.3f}, "
                       f"min={min_similarity:.3f}, anomaly={final_anomaly:.3f}")
            
            return float(final_anomaly)
            
        except Exception as e:
            logger.error(f"Quantum similarity scoring failed: {e}")
            raise
    
    def _enhanced_classical_fallback_scan(self, new_transaction: Dict[str, Any], 
                                        user_transaction_history: List[Dict[str, Any]]) -> float:
        """Enhanced classical fallback with quantum-inspired features"""
        
        logger.info("🔄 Using enhanced classical fallback for deep scan...")
        
        try:
            # Extract transaction details with validation
            amount = float(new_transaction.get('Amount', new_transaction.get('amount', 0)))
            category = new_transaction.get('Category', new_transaction.get('category', 'Unknown'))
            
            # Multi-factor analysis
            factors = []
            
            # 1. Amount-based scoring
            amount_score = self._classical_amount_analysis(amount, user_transaction_history)
            factors.append(('amount', amount_score, 0.3))
            
            # 2. Behavioral analysis
            behavioral_score = self._calculate_enhanced_behavioral_deviation(category, user_transaction_history)
            factors.append(('behavioral', behavioral_score, 0.4))
            
            # 3. Temporal analysis
            temporal_score = self._extract_temporal_features(new_transaction)
            factors.append(('temporal', temporal_score, 0.2))
            
            # 4. Pattern analysis
            pattern_score = self._calculate_amount_pattern_deviation(amount, user_transaction_history)
            factors.append(('pattern', pattern_score, 0.1))
            
            # Weighted combination
            weighted_score = sum(score * weight for name, score, weight in factors)
            
            # Log factor breakdown for transparency
            factor_details = {name: f"{score:.3f}" for name, score, weight in factors}
            logger.info(f"🔄 Classical fallback factors: {factor_details}")
            
            return float(min(1.0, weighted_score))
            
        except Exception as e:
            logger.error(f"Enhanced classical fallback failed: {e}")
            return 0.6  # Safe default
    
    def _classical_amount_analysis(self, amount: float, user_history: List[Dict[str, Any]]) -> float:
        """Classical amount-based analysis"""
        try:
            # Base scoring by amount ranges
            if amount > 100000:
                base_score = 0.9
            elif amount > 50000:
                base_score = 0.7
            elif amount > 10000:
                base_score = 0.4
            elif amount > 1000:
                base_score = 0.2
            else:
                base_score = 0.1
            
            # Adjust based on user's historical amounts
            if user_history:
                historical_amounts = [
                    float(t.get('Amount', t.get('amount', 0))) 
                    for t in user_history 
                    if t.get('Amount', t.get('amount', 0))
                ]
                
                if historical_amounts:
                    max_historical = max(historical_amounts)
                    avg_historical = np.mean(historical_amounts)
                    
                    # If amount is much higher than usual, increase risk
                    if amount > max_historical * 2:
                        base_score += 0.3
                    elif amount > avg_historical * 5:
                        base_score += 0.2
            
            return min(1.0, base_score)
            
        except Exception as e:
            logger.warning(f"Classical amount analysis failed: {e}")
            return 0.3
    
    def get_health_metrics(self) -> Dict[str, Any]:
        """Get quantum model health and performance metrics"""
        try:
            metrics = {
                'model_id': self.model_id,
                'is_quantum_available': QISKIT_AVAILABLE,
                'is_trained': self.is_trained,
                'execution_count': self.execution_count,
                'error_count': self.error_count,
                'error_rate': self.error_count / max(1, self.execution_count),
                'last_health_check': self.last_health_check.isoformat() if self.last_health_check else None,
                'uptime_hours': (datetime.now() - self.creation_timestamp).total_seconds() / 3600,
                'circuit_integrity': self.circuit_hash is not None,
                'noise_simulation': self.noise_model is not None
            }
            
            # Performance statistics
            if self.performance_history:
                execution_times = [p['execution_time'] for p in self.performance_history]
                scores = [p['score'] for p in self.performance_history]
                
                metrics['performance'] = {
                    'avg_execution_time': np.mean(execution_times),
                    'max_execution_time': np.max(execution_times),
                    'avg_score': np.mean(scores),
                    'score_std': np.std(scores),
                    'total_evaluations': len(self.performance_history)
                }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Health metrics collection failed: {e}")
            return {'error': str(e)}

# Enhanced main function
def get_enhanced_quantum_deep_scan_score(new_transaction: Dict[str, Any], 
                                       user_transaction_history: List[Dict[str, Any]]) -> float:
    """
    Enhanced convenience function for quantum deep scan with security features
    """
    qds_model = EnhancedQuantumDeepScanModel()
    return qds_model.get_quantum_deep_scan_score(new_transaction, user_transaction_history)

if __name__ == "__main__":
    # Test the enhanced quantum model
    print("🧪 Testing Enhanced Quantum Deep Scan Model...")
    
    # Sample test data with security validation
    test_transaction = {
        'Amount': 25000,
        'Category': 'Charity & Donations',
        'Date': '2024-08-27 22:30:00'
    }
    
    test_history = [
        {'Amount': 500, 'Category': 'Food & Dining'},
        {'Amount': 1200, 'Category': 'Household & Utilities'},
        {'Amount': 800, 'Category': 'Food & Dining'},
        {'Amount': 2000, 'Category': 'Personal Spending'}
    ]
    
    try:
        model = EnhancedQuantumDeepScanModel()
        score = model.get_quantum_deep_scan_score(test_transaction, test_history)
        
        print(f"🔬 Enhanced Quantum Deep Scan Score: {score:.3f}")
        print(f"🔒 Model ID: {model.model_id}")
        print(f"🛡️ Security features: {'ENABLED' if SECURITY_AVAILABLE else 'DISABLED'}")
        print(f"⚛️ Quantum backend: {'AVAILABLE' if QISKIT_AVAILABLE else 'FALLBACK'}")
        
        # Health metrics
        health = model.get_health_metrics()
        print(f"📊 Health metrics: {health}")
        
    except Exception as e:
        print(f"❌ Enhanced test failed: {e}")
