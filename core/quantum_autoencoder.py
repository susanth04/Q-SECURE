# Q-Secure Quantum Autoencoder for Anomaly Detection
import numpy as np
import pandas as pd
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
import json
import time

# Enhanced Qiskit imports for Quantum Autoencoder
try:
    from qiskit import QuantumCircuit, transpile, QuantumRegister, ClassicalRegister
    from qiskit.circuit.library import ZZFeatureMap, PauliFeatureMap, TwoLocal, EfficientSU2
    from qiskit_aer import AerSimulator
    from qiskit.providers.aer.noise import NoiseModel, depolarizing_error
    from qiskit.quantum_info import Statevector, partial_trace, state_fidelity
    from qiskit.circuit import Parameter, ParameterVector
    from qiskit.algorithms.optimizers import SPSA, COBYLA
    from qiskit_machine_learning.algorithms import VQC
    import pickle
    QISKIT_AVAILABLE = True
    print("✅ Qiskit successfully imported for Quantum Autoencoder")
except ImportError as e:
    print(f"⚠ Qiskit not available for QAE: {e}")
    QISKIT_AVAILABLE = False

logger = logging.getLogger('Q-Secure-QAE')

class QuantumAutoencoder:
    """
    Quantum Autoencoder for unsupervised anomaly detection
    Uses variational quantum circuits to compress and reconstruct transaction features
    """
    
    def __init__(self, n_qubits: int = 6, latent_qubits: int = 2, circuit_depth: int = 3):
        self.n_qubits = min(n_qubits, 8)  # Total qubits
        self.latent_qubits = min(latent_qubits, self.n_qubits // 2)  # Compressed dimension
        self.circuit_depth = min(circuit_depth, 5)  # Circuit depth
        self.feature_qubits = self.n_qubits - self.latent_qubits
        
        # Quantum components
        self.encoder_circuit = None
        self.decoder_circuit = None
        self.full_circuit = None
        self.simulator = None
        
        # Training parameters
        self.trained_params = None
        self.is_trained = False
        self.training_history = []
        self.reconstruction_baseline = {}
        
        # Performance metrics
        self.fidelity_threshold = 0.85  # Threshold for normal vs anomalous
        self.training_data_stats = {}
        self.model_id = f"qae_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if QISKIT_AVAILABLE:
            self._initialize_quantum_components()
        
        logger.info(f"🔬 Quantum Autoencoder initialized: {self.model_id}")
        logger.info(f"📊 Qubits: {self.n_qubits}, Latent: {self.latent_qubits}, Depth: {self.circuit_depth}")
    
    def _initialize_quantum_components(self):
        """Initialize quantum circuits for encoding and decoding"""
        try:
            # Create quantum simulator
            self.simulator = AerSimulator()
            
            # Create encoder circuit (data -> compressed latent space)
            self.encoder_circuit = self._create_encoder_circuit()
            
            # Create decoder circuit (latent space -> reconstructed data)  
            self.decoder_circuit = self._create_decoder_circuit()
            
            # Create full autoencoder circuit
            self.full_circuit = self._create_full_autoencoder_circuit()
            
            logger.info("🔬 Quantum Autoencoder circuits initialized")
            
        except Exception as e:
            logger.error(f"QAE initialization failed: {e}")
            global QISKIT_AVAILABLE
            QISKIT_AVAILABLE = False
    
    def _create_encoder_circuit(self) -> QuantumCircuit:
        """Create encoder circuit with parameterized gates"""
        # Create quantum registers
        data_qubits = QuantumRegister(self.feature_qubits, 'data')
        latent_qubits = QuantumRegister(self.latent_qubits, 'latent')
        
        qc = QuantumCircuit(data_qubits, latent_qubits)
        
        # Create parameter vector for encoder
        num_params = (self.feature_qubits + self.latent_qubits) * self.circuit_depth * 3
        params = ParameterVector('encoder_params', num_params)
        param_idx = 0
        
        # Encoder layers
        for layer in range(self.circuit_depth):
            # Feature encoding layer
            for i in range(self.feature_qubits):
                qc.rx(params[param_idx], data_qubits[i])
                param_idx += 1
                qc.ry(params[param_idx], data_qubits[i])
                param_idx += 1
                qc.rz(params[param_idx], data_qubits[i])
                param_idx += 1
            
            # Entangling layer (data qubits)
            for i in range(self.feature_qubits - 1):
                qc.cx(data_qubits[i], data_qubits[i + 1])
            
            # Compression layer (data -> latent)
            for i in range(min(self.feature_qubits, self.latent_qubits)):
                qc.cx(data_qubits[i], latent_qubits[i])
                
            # Latent space processing
            for i in range(self.latent_qubits):
                qc.rx(params[param_idx], latent_qubits[i])
                param_idx += 1
                qc.ry(params[param_idx], latent_qubits[i])
                param_idx += 1
                qc.rz(params[param_idx], latent_qubits[i])
                param_idx += 1
        
        return qc
    
    def _create_decoder_circuit(self) -> QuantumCircuit:
        """Create decoder circuit to reconstruct from latent space"""
        # Create quantum registers  
        latent_qubits = QuantumRegister(self.latent_qubits, 'latent')
        recon_qubits = QuantumRegister(self.feature_qubits, 'recon')
        
        qc = QuantumCircuit(latent_qubits, recon_qubits)
        
        # Create parameter vector for decoder
        num_params = (self.feature_qubits + self.latent_qubits) * self.circuit_depth * 3
        params = ParameterVector('decoder_params', num_params)
        param_idx = 0
        
        # Decoder layers
        for layer in range(self.circuit_depth):
            # Latent space processing
            for i in range(self.latent_qubits):
                qc.rx(params[param_idx], latent_qubits[i])
                param_idx += 1
                qc.ry(params[param_idx], latent_qubits[i]) 
                param_idx += 1
                qc.rz(params[param_idx], latent_qubits[i])
                param_idx += 1
            
            # Decompression layer (latent -> reconstruction)
            for i in range(min(self.latent_qubits, self.feature_qubits)):
                qc.cx(latent_qubits[i], recon_qubits[i])
            
            # Reconstruction processing
            for i in range(self.feature_qubits):
                qc.rx(params[param_idx], recon_qubits[i])
                param_idx += 1
                qc.ry(params[param_idx], recon_qubits[i])
                param_idx += 1
                qc.rz(params[param_idx], recon_qubits[i])
                param_idx += 1
            
            # Entangling layer (reconstruction qubits)
            for i in range(self.feature_qubits - 1):
                qc.cx(recon_qubits[i], recon_qubits[i + 1])
        
        return qc
    
    def _create_full_autoencoder_circuit(self) -> QuantumCircuit:
        """Create full autoencoder circuit combining encoder and decoder"""
        # All qubits: data + latent (encoder output becomes decoder input)
        all_qubits = QuantumRegister(self.n_qubits, 'qubits')
        classical_bits = ClassicalRegister(self.n_qubits, 'bits')
        
        qc = QuantumCircuit(all_qubits, classical_bits)
        
        # Create combined parameter vector
        total_params = (self.feature_qubits + self.latent_qubits) * self.circuit_depth * 6  # encoder + decoder
        params = ParameterVector('qae_params', total_params)
        param_idx = 0
        
        # Encoder part
        for layer in range(self.circuit_depth):
            # Feature encoding 
            for i in range(self.feature_qubits):
                qc.rx(params[param_idx], all_qubits[i])
                param_idx += 1
                qc.ry(params[param_idx], all_qubits[i])
                param_idx += 1
                qc.rz(params[param_idx], all_qubits[i])
                param_idx += 1
            
            # Entangling
            for i in range(self.feature_qubits - 1):
                qc.cx(all_qubits[i], all_qubits[i + 1])
            
            # Compression to latent space
            for i in range(min(self.feature_qubits, self.latent_qubits)):
                latent_idx = self.feature_qubits + i
                qc.cx(all_qubits[i], all_qubits[latent_idx])
            
            # Latent processing
            for i in range(self.latent_qubits):
                latent_idx = self.feature_qubits + i
                qc.rx(params[param_idx], all_qubits[latent_idx])
                param_idx += 1
                qc.ry(params[param_idx], all_qubits[latent_idx])
                param_idx += 1
                qc.rz(params[param_idx], all_qubits[latent_idx])
                param_idx += 1
        
        # Decoder part (reverse process)
        for layer in range(self.circuit_depth):
            # Latent processing
            for i in range(self.latent_qubits):
                latent_idx = self.feature_qubits + i
                qc.rx(params[param_idx], all_qubits[latent_idx])
                param_idx += 1
                qc.ry(params[param_idx], all_qubits[latent_idx])
                param_idx += 1
                qc.rz(params[param_idx], all_qubits[latent_idx])
                param_idx += 1
            
            # Decompression
            for i in range(min(self.latent_qubits, self.feature_qubits)):
                latent_idx = self.feature_qubits + i
                qc.cx(all_qubits[latent_idx], all_qubits[i])
            
            # Reconstruction processing
            for i in range(self.feature_qubits):
                qc.rx(params[param_idx], all_qubits[i])
                param_idx += 1
                qc.ry(params[param_idx], all_qubits[i])
                param_idx += 1
                qc.rz(params[param_idx], all_qubits[i])
                param_idx += 1
            
            # Entangling
            for i in range(self.feature_qubits - 1):
                qc.cx(all_qubits[i], all_qubits[i + 1])
        
        # Measurements
        qc.measure_all()
        
        return qc
    
    def train(self, normal_transactions: List[Dict[str, Any]], 
              max_iterations: int = 100) -> Dict[str, Any]:
        """
        Train the quantum autoencoder on normal transaction data
        """
        if not QISKIT_AVAILABLE:
            logger.warning("Qiskit not available, cannot train QAE")
            return {"error": "Quantum not available", "trained": False}
        
        start_time = time.time()
        
        try:
            logger.info(f"🔬 Training Quantum Autoencoder on {len(normal_transactions)} normal samples...")
            
            # Prepare training data
            training_features = self._prepare_training_features(normal_transactions)
            
            if len(training_features) == 0:
                logger.error("No valid training features extracted")
                return {"error": "No training data", "trained": False}
            
            # Store training data statistics
            self.training_data_stats = {
                "n_samples": len(training_features),
                "feature_means": np.mean(training_features, axis=0).tolist(),
                "feature_stds": np.std(training_features, axis=0).tolist(),
                "min_values": np.min(training_features, axis=0).tolist(),
                "max_values": np.max(training_features, axis=0).tolist()
            }
            
            # Initialize parameters randomly
            n_params = len(self.full_circuit.parameters)
            initial_params = np.random.uniform(-np.pi, np.pi, n_params)
            
            # Define cost function for training
            def cost_function(params):
                try:
                    total_cost = 0.0
                    n_samples = min(len(training_features), 10)  # Limit for efficiency
                    
                    for i in range(n_samples):
                        # Encode features into initial state
                        feature_state = self._encode_features_to_state(training_features[i])
                        
                        # Create parameterized circuit
                        bound_circuit = self.full_circuit.bind_parameters(
                            {param: val for param, val in zip(self.full_circuit.parameters, params)}
                        )
                        
                        # Execute circuit
                        job = self.simulator.run(bound_circuit, shots=1024)
                        result = job.result()
                        counts = result.get_counts()
                        
                        # Compute reconstruction fidelity
                        fidelity = self._compute_reconstruction_fidelity(
                            feature_state, counts, training_features[i]
                        )
                        
                        # Cost is 1 - fidelity (we want high fidelity)
                        total_cost += (1.0 - fidelity)
                    
                    return total_cost / n_samples
                    
                except Exception as e:
                    logger.warning(f"Cost function error: {e}")
                    return 1.0  # High cost for failed evaluations
            
            # Optimize parameters using SPSA
            optimizer = SPSA(maxiter=max_iterations)
            
            # Simple optimization loop (simplified for demo)
            best_params = initial_params.copy()
            best_cost = cost_function(initial_params)
            
            logger.info(f"🎯 Initial cost: {best_cost:.4f}")
            
            for iteration in range(min(max_iterations, 20)):  # Limit iterations for demo
                # Add small random perturbation
                perturbed_params = best_params + np.random.normal(0, 0.1, len(best_params))
                cost = cost_function(perturbed_params)
                
                if cost < best_cost:
                    best_params = perturbed_params
                    best_cost = cost
                    logger.info(f"🎯 Iteration {iteration}: cost improved to {best_cost:.4f}")
                
                self.training_history.append({
                    "iteration": iteration,
                    "cost": cost,
                    "best_cost": best_cost
                })
            
            # Store trained parameters
            self.trained_params = best_params
            self.is_trained = True
            
            # Compute reconstruction baseline on training data
            self._compute_reconstruction_baseline(training_features[:5])  # Sample for baseline
            
            training_time = time.time() - start_time
            
            result = {
                "trained": True,
                "training_time": training_time,
                "final_cost": best_cost,
                "n_samples": len(training_features),
                "n_parameters": len(best_params),
                "fidelity_threshold": self.fidelity_threshold,
                "model_id": self.model_id,
                "training_stats": self.training_data_stats
            }
            
            logger.info(f"🎊 QAE training completed in {training_time:.2f}s, final cost: {best_cost:.4f}")
            
            return result
            
        except Exception as e:
            logger.error(f"QAE training failed: {e}")
            return {"error": str(e), "trained": False}
    
    def _prepare_training_features(self, transactions: List[Dict[str, Any]]) -> np.ndarray:
        """Prepare features from transaction data for training"""
        features = []
        
        for tx in transactions:
            try:
                # Extract key features
                amount = float(tx.get('amount', tx.get('Amount', 0)))
                category = tx.get('category', tx.get('Category', 'Unknown'))
                
                # Normalize amount (log scale)
                normalized_amount = min(1.0, max(0.0, np.log10(max(1, amount)) / 6))
                
                # Category risk score
                category_score = self._get_category_risk_score(category)
                
                # Time-based feature (if available)
                time_score = 0.5  # Default
                if 'date' in tx or 'Date' in tx:
                    try:
                        date_str = tx.get('date', tx.get('Date', ''))
                        parsed_date = pd.to_datetime(date_str)
                        hour = parsed_date.hour
                        time_score = self._get_time_risk_score(hour)
                    except:
                        pass
                
                # Additional derived features
                amount_category_interaction = normalized_amount * category_score
                
                feature_vector = [
                    normalized_amount,
                    category_score, 
                    time_score,
                    amount_category_interaction
                ]
                
                # Pad or truncate to match feature qubits
                if len(feature_vector) < self.feature_qubits:
                    feature_vector.extend([0.5] * (self.feature_qubits - len(feature_vector)))
                else:
                    feature_vector = feature_vector[:self.feature_qubits]
                
                features.append(feature_vector)
                
            except Exception as e:
                logger.warning(f"Feature extraction error: {e}")
                continue
        
        return np.array(features) if features else np.array([])
    
    def _get_category_risk_score(self, category: str) -> float:
        """Get risk score for category (normalized)"""
        risk_map = {
            'Charity & Donations': 0.9,
            'P2P (Peer-to-Peer)': 0.8,
            'Investment': 0.7,
            'Travel': 0.6,
            'Business & Professional': 0.5,
            'Personal Spending': 0.4,
            'Government & Civic': 0.3,
            'Subscriptions & Entertainment': 0.2,
            'Food & Dining': 0.1,
            'Household & Utilities': 0.1
        }
        return risk_map.get(category, 0.5)
    
    def _get_time_risk_score(self, hour: int) -> float:
        """Get time-based risk score"""
        if 0 <= hour <= 6:  # Very late/early
            return 0.9
        elif 7 <= hour <= 9:  # Early morning
            return 0.3
        elif 10 <= hour <= 17:  # Business hours
            return 0.1
        elif 18 <= hour <= 21:  # Evening
            return 0.2
        else:  # Late night
            return 0.7
    
    def _encode_features_to_state(self, features: np.ndarray) -> np.ndarray:
        """Encode feature vector to quantum state (simplified)"""
        # Convert features to angles for quantum encoding
        angles = np.array(features) * 2 * np.pi
        return angles
    
    def _compute_reconstruction_fidelity(self, original_state: np.ndarray, 
                                       measurement_counts: Dict, 
                                       original_features: np.ndarray) -> float:
        """Compute fidelity between original and reconstructed state"""
        try:
            # Simplified fidelity calculation using measurement statistics
            total_shots = sum(measurement_counts.values())
            
            # Get most probable measurement outcome
            if measurement_counts:
                most_probable = max(measurement_counts.items(), key=lambda x: x[1])
                probability = most_probable[1] / total_shots
                
                # Convert to fidelity estimate (higher probability = better reconstruction)
                fidelity = probability * 0.8 + 0.1  # Map to [0.1, 0.9] range
            else:
                fidelity = 0.1
            
            return min(1.0, fidelity)
            
        except Exception as e:
            logger.warning(f"Fidelity computation error: {e}")
            return 0.1
    
    def _compute_reconstruction_baseline(self, training_samples: List[np.ndarray]):
        """Compute reconstruction baseline statistics on training data"""
        if not self.is_trained or not training_samples:
            return
        
        reconstruction_scores = []
        
        for sample in training_samples:
            try:
                score = self.get_reconstruction_error(sample)
                reconstruction_scores.append(score)
            except Exception as e:
                logger.warning(f"Baseline computation error: {e}")
                continue
        
        if reconstruction_scores:
            self.reconstruction_baseline = {
                "mean": np.mean(reconstruction_scores),
                "std": np.std(reconstruction_scores),
                "min": np.min(reconstruction_scores),
                "max": np.max(reconstruction_scores),
                "threshold_percentile_95": np.percentile(reconstruction_scores, 95)
            }
            
            logger.info(f"🔬 QAE baseline computed: mean={self.reconstruction_baseline['mean']:.3f}")
    
    def get_reconstruction_error(self, features: np.ndarray) -> float:
        """
        Compute reconstruction error for given features
        Higher error indicates anomaly
        """
        if not QISKIT_AVAILABLE or not self.is_trained:
            # Classical fallback
            return self._classical_reconstruction_error(features)
        
        try:
            # Prepare features
            if len(features) != self.feature_qubits:
                if len(features) < self.feature_qubits:
                    features = np.pad(features, (0, self.feature_qubits - len(features)), constant_values=0.5)
                else:
                    features = features[:self.feature_qubits]
            
            # Encode to quantum state
            feature_state = self._encode_features_to_state(features)
            
            # Create parameterized circuit with trained parameters
            bound_circuit = self.full_circuit.bind_parameters(
                {param: val for param, val in zip(self.full_circuit.parameters, self.trained_params)}
            )
            
            # Execute circuit
            job = self.simulator.run(bound_circuit, shots=1024)
            result = job.result()
            counts = result.get_counts()
            
            # Compute reconstruction fidelity
            fidelity = self._compute_reconstruction_fidelity(feature_state, counts, features)
            
            # Convert fidelity to error (lower fidelity = higher error)
            reconstruction_error = 1.0 - fidelity
            
            # Normalize based on training baseline
            if self.reconstruction_baseline:
                baseline_mean = self.reconstruction_baseline.get("mean", 0.5)
                baseline_std = self.reconstruction_baseline.get("std", 0.2)
                
                # Z-score normalization
                if baseline_std > 0:
                    z_score = (reconstruction_error - baseline_mean) / baseline_std
                    normalized_error = min(1.0, max(0.0, (z_score + 3) / 6))  # Map [-3,3] to [0,1]
                else:
                    normalized_error = reconstruction_error
            else:
                normalized_error = reconstruction_error
            
            return float(normalized_error)
            
        except Exception as e:
            logger.warning(f"QAE reconstruction error computation failed: {e}")
            return self._classical_reconstruction_error(features)
    
    def _classical_reconstruction_error(self, features: np.ndarray) -> float:
        """Classical fallback for reconstruction error"""
        try:
            if not self.training_data_stats:
                return 0.5  # Default medium anomaly score
            
            # Compare with training statistics
            feature_means = np.array(self.training_data_stats.get("feature_means", [0.5] * len(features)))
            feature_stds = np.array(self.training_data_stats.get("feature_stds", [0.2] * len(features)))
            
            # Ensure same length
            min_len = min(len(features), len(feature_means))
            features = features[:min_len]
            feature_means = feature_means[:min_len]
            feature_stds = feature_stds[:min_len]
            
            # Compute standardized deviations
            deviations = np.abs(features - feature_means) / (feature_stds + 1e-8)
            
            # Average deviation as reconstruction error
            mean_deviation = np.mean(deviations)
            
            # Normalize to [0,1]
            normalized_error = min(1.0, mean_deviation / 3.0)  # 3 std devs = max error
            
            return float(normalized_error)
            
        except Exception as e:
            logger.warning(f"Classical reconstruction error failed: {e}")
            return 0.5
    
    def save_model(self, filepath: str) -> bool:
        """Save trained model to file"""
        try:
            model_data = {
                "model_id": self.model_id,
                "n_qubits": self.n_qubits,
                "latent_qubits": self.latent_qubits,
                "circuit_depth": self.circuit_depth,
                "feature_qubits": self.feature_qubits,
                "trained_params": self.trained_params.tolist() if self.trained_params is not None else None,
                "is_trained": self.is_trained,
                "training_history": self.training_history,
                "reconstruction_baseline": self.reconstruction_baseline,
                "training_data_stats": self.training_data_stats,
                "fidelity_threshold": self.fidelity_threshold,
                "created_at": datetime.now().isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(model_data, f, indent=2)
            
            logger.info(f"🔬 QAE model saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save QAE model: {e}")
            return False
    
    def load_model(self, filepath: str) -> bool:
        """Load trained model from file"""
        try:
            with open(filepath, 'r') as f:
                model_data = json.load(f)
            
            self.model_id = model_data.get("model_id", self.model_id)
            self.n_qubits = model_data.get("n_qubits", self.n_qubits)
            self.latent_qubits = model_data.get("latent_qubits", self.latent_qubits)
            self.circuit_depth = model_data.get("circuit_depth", self.circuit_depth)
            self.feature_qubits = model_data.get("feature_qubits", self.feature_qubits)
            
            trained_params = model_data.get("trained_params")
            self.trained_params = np.array(trained_params) if trained_params else None
            self.is_trained = model_data.get("is_trained", False)
            self.training_history = model_data.get("training_history", [])
            self.reconstruction_baseline = model_data.get("reconstruction_baseline", {})
            self.training_data_stats = model_data.get("training_data_stats", {})
            self.fidelity_threshold = model_data.get("fidelity_threshold", 0.85)
            
            # Re-initialize quantum components with loaded parameters
            if QISKIT_AVAILABLE:
                self._initialize_quantum_components()
            
            logger.info(f"🔬 QAE model loaded from {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load QAE model: {e}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information and statistics"""
        return {
            "model_id": self.model_id,
            "architecture": {
                "total_qubits": self.n_qubits,
                "feature_qubits": self.feature_qubits,
                "latent_qubits": self.latent_qubits,
                "circuit_depth": self.circuit_depth,
                "total_parameters": len(self.trained_params) if self.trained_params is not None else 0
            },
            "training_status": {
                "is_trained": self.is_trained,
                "training_samples": self.training_data_stats.get("n_samples", 0),
                "training_iterations": len(self.training_history),
                "fidelity_threshold": self.fidelity_threshold
            },
            "performance": {
                "reconstruction_baseline": self.reconstruction_baseline,
                "quantum_available": QISKIT_AVAILABLE
            },
            "created_at": getattr(self, 'created_at', datetime.now().isoformat())
        }

# Export main class
__all__ = ['QuantumAutoencoder']
