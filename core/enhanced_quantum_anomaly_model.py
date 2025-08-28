# Q-Secure Enhanced Quantum Anomaly Detection with Dual Models
import numpy as np
import pandas as pd
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
import json
import time
import os

# Import quantum autoencoder
from quantum_autoencoder import QuantumAutoencoder, QISKIT_AVAILABLE

logger = logging.getLogger('Q-Secure-Enhanced-Anomaly')

# Import existing quantum components
try:
    from enhanced_quantum_model import EnhancedQuantumDeepScanModel
    from advanced_quantum_model import AdvancedQuantumFraudModel
    ENHANCED_MODELS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Enhanced models not available: {e}")
    ENHANCED_MODELS_AVAILABLE = False

class EnhancedQuantumAnomalyDetectionModel:
    """
    Enhanced Quantum Anomaly Detection integrating:
    1. Quantum Kernel SVM (existing)
    2. Quantum Autoencoder (new unsupervised)
    3. Score fusion and calibration
    """
    
    def __init__(self, kernel_model_params: Dict = None, qae_model_params: Dict = None):
        self.model_id = f"qad_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize component models
        self.kernel_model = None
        self.qae_model = None
        
        # Model parameters
        kernel_params = kernel_model_params or {"feature_dim": 4, "reps": 2}
        qae_params = qae_model_params or {"n_qubits": 6, "latent_qubits": 2, "circuit_depth": 3}
        
        # Scoring and fusion parameters
        self.kernel_weight = 0.6  # Weight for kernel model
        self.qae_weight = 0.4     # Weight for autoencoder model
        self.calibration_params = {}
        self.is_calibrated = False
        
        # Performance tracking
        self.execution_history = []
        self.calibration_history = []
        
        # Training data storage (for per-user models)
        self.user_training_data = {}  # user_id -> normal transactions
        self.global_baseline_data = []
        
        try:
            # Initialize Quantum Kernel model
            if ENHANCED_MODELS_AVAILABLE:
                self.kernel_model = EnhancedQuantumDeepScanModel(**kernel_params)
                logger.info("Quantum Kernel model initialized")
            
            # Initialize Quantum Autoencoder
            if QISKIT_AVAILABLE:
                self.qae_model = QuantumAutoencoder(**qae_params)
                logger.info("Quantum Autoencoder initialized")

            logger.info(f"Enhanced Quantum Anomaly Detection initialized: {self.model_id}")
            
        except Exception as e:
            logger.error(f"Enhanced QAD initialization failed: {e}")
            
    def train_user_baseline(self, user_id: str, normal_transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Train user-specific baseline for both models
        """
        logger.info(f"Training user baseline for {user_id} with {len(normal_transactions)} samples")
        
        results = {
            "user_id": user_id,
            "training_timestamp": datetime.now().isoformat(),
            "kernel_trained": False,
            "qae_trained": False,
            "samples_used": len(normal_transactions)
        }
        
        # Store user training data
        self.user_training_data[user_id] = normal_transactions.copy()
        
        try:
            # Train Quantum Autoencoder (unsupervised)
            if self.qae_model:
                qae_result = self.qae_model.train(normal_transactions, max_iterations=50)
                results["qae_result"] = qae_result
                results["qae_trained"] = qae_result.get("trained", False)
                
                if results["qae_trained"]:
                    logger.info(f"✅ QAE trained for user {user_id}")
                
                # Save user-specific QAE model
                model_dir = "data/models"
                os.makedirs(model_dir, exist_ok=True)
                qae_path = os.path.join(model_dir, f"qae_user_{user_id}.json")
                self.qae_model.save_model(qae_path)
            
            # For kernel model, we rely on its existing similarity-based approach
            # No explicit training needed as it uses dynamic similarity scoring
            results["kernel_trained"] = self.kernel_model is not None
            
            return results
            
        except Exception as e:
            logger.error(f"User baseline training failed: {e}")
            results["error"] = str(e)
            return results
    
    def train_global_baseline(self, normal_transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Train global baseline model on aggregated normal transactions
        """
        logger.info(f"Training global baseline with {len(normal_transactions)} samples")
        
        self.global_baseline_data = normal_transactions.copy()
        
        results = {
            "training_timestamp": datetime.now().isoformat(),
            "global_qae_trained": False,
            "samples_used": len(normal_transactions)
        }
        
        try:
            # Train global QAE model
            if self.qae_model:
                qae_result = self.qae_model.train(normal_transactions, max_iterations=100)
                results["qae_result"] = qae_result
                results["global_qae_trained"] = qae_result.get("trained", False)
                
                if results["global_qae_trained"]:
                    logger.info("✅ Global QAE baseline trained")
                
                # Save global QAE model
                model_dir = "data/models"
                os.makedirs(model_dir, exist_ok=True)
                global_qae_path = os.path.join(model_dir, "qae_global_baseline.json")
                self.qae_model.save_model(global_qae_path)
            
            return results
            
        except Exception as e:
            logger.error(f"Global baseline training failed: {e}")
            results["error"] = str(e)
            return results
    
    def get_quantum_anomaly_scores(self, transaction_data: Dict[str, Any], 
                                  user_history: List[Dict[str, Any]], 
                                  user_id: str = None) -> Dict[str, Any]:
        """
        Get anomaly scores from both quantum models with fusion
        """
        start_time = time.time()
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "kernel_score": 0.5,
            "qae_score": 0.5,
            "quantum_score": 0.5,
            "processing_time_ms": 0.0,
            "model_availability": {
                "kernel_available": self.kernel_model is not None,
                "qae_available": self.qae_model is not None and self.qae_model.is_trained
            },
            "score_breakdown": {},
            "confidence": 0.7
        }
        
        try:
            # 1. Get Quantum Kernel Score (similarity-based)
            kernel_score = self._get_kernel_score(transaction_data, user_history)
            result["kernel_score"] = kernel_score
            
            # 2. Get Quantum Autoencoder Score (reconstruction error-based)  
            qae_score = self._get_qae_score(transaction_data, user_id)
            result["qae_score"] = qae_score
            
            # 3. Fusion of scores
            fused_score = self._fuse_quantum_scores(kernel_score, qae_score)
            result["quantum_score"] = fused_score
            
            # 4. Calculate confidence based on model agreement
            confidence = self._calculate_confidence(kernel_score, qae_score, result["model_availability"])
            result["confidence"] = confidence
            
            # Store detailed breakdown
            result["score_breakdown"] = {
                "kernel_weight": self.kernel_weight,
                "qae_weight": self.qae_weight,
                "kernel_contribution": kernel_score * self.kernel_weight,
                "qae_contribution": qae_score * self.qae_weight,
                "score_agreement": abs(kernel_score - qae_score),
                "fusion_method": "weighted_average"
            }
            
            # Processing time
            processing_time = (time.time() - start_time) * 1000
            result["processing_time_ms"] = processing_time
            
            # Store execution history
            self.execution_history.append({
                "timestamp": result["timestamp"],
                "user_id": user_id,
                "scores": {
                    "kernel": kernel_score,
                    "qae": qae_score,
                    "fused": fused_score
                },
                "processing_time_ms": processing_time
            })
            
            # Keep history limited
            if len(self.execution_history) > 1000:
                self.execution_history = self.execution_history[-1000:]
            
            logger.info(f"Quantum anomaly analysis: K={kernel_score:.3f}, QAE={qae_score:.3f}, "
                       f"Fused={fused_score:.3f} ({processing_time:.1f}ms)")
            
            return result
            
        except Exception as e:
            logger.error(f"Quantum anomaly scoring failed: {e}")
            result["error"] = str(e)
            result["processing_time_ms"] = (time.time() - start_time) * 1000
            return result
    
    def _get_kernel_score(self, transaction_data: Dict[str, Any], 
                         user_history: List[Dict[str, Any]]) -> float:
        """Get score from Quantum Kernel model"""
        try:
            if not self.kernel_model:
                return 0.5  # Default medium risk
            
            # Use existing quantum deep scan method
            kernel_score = self.kernel_model.get_quantum_deep_scan_score(
                transaction_data, user_history
            )
            
            # Normalize to [0,1] if needed
            return min(1.0, max(0.0, float(kernel_score)))
            
        except Exception as e:
            logger.warning(f"Kernel score computation failed: {e}")
            return 0.5  # Fallback
    
    def _get_qae_score(self, transaction_data: Dict[str, Any], user_id: str = None) -> float:
        """Get score from Quantum Autoencoder model"""
        try:
            if not self.qae_model or not self.qae_model.is_trained:
                return 0.5  # Default medium risk
            
            # Load user-specific model if available
            if user_id:
                user_model_path = f"data/models/qae_user_{user_id}.json"
                if os.path.exists(user_model_path):
                    user_qae = QuantumAutoencoder()
                    if user_qae.load_model(user_model_path):
                        return self._compute_qae_score_from_model(transaction_data, user_qae)
            
            # Use global model
            return self._compute_qae_score_from_model(transaction_data, self.qae_model)
            
        except Exception as e:
            logger.warning(f"QAE score computation failed: {e}")
            return 0.5  # Fallback
    
    def _compute_qae_score_from_model(self, transaction_data: Dict[str, Any], 
                                     qae_model: QuantumAutoencoder) -> float:
        """Compute QAE score from given model"""
        try:
            # Extract features for QAE
            features = self._extract_qae_features(transaction_data)
            
            # Get reconstruction error (higher = more anomalous)
            reconstruction_error = qae_model.get_reconstruction_error(features)
            
            # Return normalized anomaly score
            return float(reconstruction_error)
            
        except Exception as e:
            logger.warning(f"QAE score computation error: {e}")
            return 0.5
    
    def _extract_qae_features(self, transaction_data: Dict[str, Any]) -> np.ndarray:
        """Extract features for QAE processing"""
        try:
            # Extract key features
            amount = float(transaction_data.get('amount', transaction_data.get('Amount', 0)))
            category = transaction_data.get('category', transaction_data.get('Category', 'Unknown'))
            
            # Normalize amount (log scale)
            normalized_amount = min(1.0, max(0.0, np.log10(max(1, amount)) / 6))
            
            # Category risk score
            category_score = self._get_category_risk_score(category)
            
            # Time-based feature
            time_score = 0.5  # Default
            current_hour = datetime.now().hour
            time_score = self._get_time_risk_score(current_hour)
            
            # Amount-category interaction
            amount_category_interaction = normalized_amount * category_score
            
            # Return feature vector
            features = np.array([
                normalized_amount,
                category_score,
                time_score, 
                amount_category_interaction
            ])
            
            return features
            
        except Exception as e:
            logger.warning(f"QAE feature extraction failed: {e}")
            return np.array([0.5, 0.5, 0.5, 0.5])  # Safe defaults
    
    def _get_category_risk_score(self, category: str) -> float:
        """Get category risk score"""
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
    
    def _fuse_quantum_scores(self, kernel_score: float, qae_score: float) -> float:
        """
        Fuse scores from both quantum models
        """
        try:
            # Weighted average fusion
            fused_score = (kernel_score * self.kernel_weight + qae_score * self.qae_weight)
            
            # Apply calibration if available
            if self.is_calibrated and self.calibration_params:
                fused_score = self._apply_calibration(fused_score)
            
            return min(1.0, max(0.0, float(fused_score)))
            
        except Exception as e:
            logger.warning(f"Score fusion failed: {e}")
            return max(kernel_score, qae_score)  # Fallback to max
    
    def _calculate_confidence(self, kernel_score: float, qae_score: float, 
                            model_availability: Dict[str, bool]) -> float:
        """Calculate confidence based on model agreement and availability"""
        try:
            base_confidence = 0.7
            
            # Boost confidence if both models are available
            if model_availability.get("kernel_available", False) and model_availability.get("qae_available", False):
                base_confidence = 0.85
                
                # Agreement bonus/penalty
                agreement = 1.0 - abs(kernel_score - qae_score)  # [0,1], higher is better
                agreement_bonus = agreement * 0.1
                base_confidence += agreement_bonus
            elif model_availability.get("kernel_available", False) or model_availability.get("qae_available", False):
                base_confidence = 0.75  # Single model available
            else:
                base_confidence = 0.5   # No quantum models available
            
            # Score certainty bonus
            avg_score = (kernel_score + qae_score) / 2
            if avg_score < 0.2 or avg_score > 0.8:  # Very certain scores
                base_confidence += 0.1
            
            return min(1.0, base_confidence)
            
        except Exception as e:
            logger.warning(f"Confidence calculation failed: {e}")
            return 0.7
    
    def calibrate_quantum(self, validation_transactions: List[Dict[str, Any]], 
                         true_labels: List[int]) -> Dict[str, Any]:
        """
        Calibrate quantum models against ensemble baseline
        """
        logger.info(f"🎯 Calibrating quantum models with {len(validation_transactions)} samples")
        
        start_time = time.time()
        calibration_result = {
            "calibration_timestamp": datetime.now().isoformat(),
            "samples_used": len(validation_transactions),
            "kernel_metrics": {},
            "qae_metrics": {},
            "ensemble_metrics": {},
            "calibration_applied": False
        }
        
        try:
            if len(validation_transactions) != len(true_labels):
                raise ValueError("Validation transactions and labels must have same length")
            
            # Get scores from quantum models
            kernel_scores = []
            qae_scores = []
            fused_scores = []
            
            for i, tx in enumerate(validation_transactions):
                result = self.get_quantum_anomaly_scores(tx, [], user_id=f"calibration_user_{i}")
                kernel_scores.append(result["kernel_score"])
                qae_scores.append(result["qae_score"])
                fused_scores.append(result["quantum_score"])
            
            # Convert to numpy arrays
            kernel_scores = np.array(kernel_scores)
            qae_scores = np.array(qae_scores)
            fused_scores = np.array(fused_scores)
            true_labels = np.array(true_labels)
            
            # Compute metrics for each model
            calibration_result["kernel_metrics"] = self._compute_calibration_metrics(
                kernel_scores, true_labels, "Quantum Kernel"
            )
            calibration_result["qae_metrics"] = self._compute_calibration_metrics(
                qae_scores, true_labels, "Quantum Autoencoder"
            )
            calibration_result["fused_metrics"] = self._compute_calibration_metrics(
                fused_scores, true_labels, "Fused Quantum"
            )
            
            # Ensemble baseline (simplified)
            ensemble_scores = self._compute_ensemble_baseline(validation_transactions)
            calibration_result["ensemble_metrics"] = self._compute_calibration_metrics(
                ensemble_scores, true_labels, "Ensemble Baseline"
            )
            
            # Compute calibration parameters
            self.calibration_params = self._compute_calibration_parameters(
                fused_scores, ensemble_scores, true_labels
            )
            
            self.is_calibrated = True
            calibration_result["calibration_applied"] = True
            calibration_result["calibration_params"] = self.calibration_params
            
            # Store calibration history
            self.calibration_history.append(calibration_result)
            
            calibration_time = time.time() - start_time
            calibration_result["calibration_time"] = calibration_time
            
            logger.info(f"🎊 Quantum calibration completed in {calibration_time:.2f}s")
            
            return calibration_result
            
        except Exception as e:
            logger.error(f"Quantum calibration failed: {e}")
            calibration_result["error"] = str(e)
            return calibration_result
    
    def _compute_calibration_metrics(self, scores: np.ndarray, labels: np.ndarray, 
                                   model_name: str) -> Dict[str, Any]:
        """Compute calibration metrics for a model"""
        try:
            # Convert scores to binary predictions using threshold 0.5
            predictions = (scores > 0.5).astype(int)
            
            # Basic metrics
            if len(labels) > 0:
                accuracy = np.mean(predictions == labels)
                precision = np.sum((predictions == 1) & (labels == 1)) / max(1, np.sum(predictions == 1))
                recall = np.sum((predictions == 1) & (labels == 1)) / max(1, np.sum(labels == 1))
                f1_score = 2 * precision * recall / max(1e-8, precision + recall)
                
                # Distribution metrics
                score_mean = np.mean(scores)
                score_std = np.std(scores)
                
                return {
                    "model_name": model_name,
                    "accuracy": float(accuracy),
                    "precision": float(precision),
                    "recall": float(recall),
                    "f1_score": float(f1_score),
                    "score_mean": float(score_mean),
                    "score_std": float(score_std),
                    "score_min": float(np.min(scores)),
                    "score_max": float(np.max(scores))
                }
            else:
                return {"model_name": model_name, "error": "No labels provided"}
                
        except Exception as e:
            logger.warning(f"Metrics computation failed for {model_name}: {e}")
            return {"model_name": model_name, "error": str(e)}
    
    def _compute_ensemble_baseline(self, transactions: List[Dict[str, Any]]) -> np.ndarray:
        """Compute ensemble baseline scores (simplified)"""
        try:
            scores = []
            
            for tx in transactions:
                # Simplified ensemble logic
                amount = float(tx.get('amount', tx.get('Amount', 0)))
                category = tx.get('category', tx.get('Category', 'Unknown'))
                
                # Basic risk factors
                amount_risk = min(1.0, amount / 10000.0)  # Higher amounts = higher risk
                category_risk = self._get_category_risk_score(category)
                
                # Simple ensemble score
                ensemble_score = (amount_risk * 0.4 + category_risk * 0.6)
                scores.append(ensemble_score)
            
            return np.array(scores)
            
        except Exception as e:
            logger.warning(f"Ensemble baseline computation failed: {e}")
            return np.array([0.5] * len(transactions))
    
    def _compute_calibration_parameters(self, quantum_scores: np.ndarray, 
                                      ensemble_scores: np.ndarray, 
                                      true_labels: np.ndarray) -> Dict[str, Any]:
        """Compute parameters to align quantum scores with ensemble baseline"""
        try:
            # Simple linear calibration: quantum_calibrated = a * quantum + b
            # Goal: align score distributions
            
            quantum_mean = np.mean(quantum_scores)
            quantum_std = np.std(quantum_scores)
            ensemble_mean = np.mean(ensemble_scores)
            ensemble_std = np.std(ensemble_scores)
            
            # Linear transformation parameters
            if quantum_std > 1e-8:
                scale_factor = ensemble_std / quantum_std
                offset = ensemble_mean - scale_factor * quantum_mean
            else:
                scale_factor = 1.0
                offset = ensemble_mean - quantum_mean
            
            return {
                "scale_factor": float(scale_factor),
                "offset": float(offset),
                "quantum_mean": float(quantum_mean),
                "quantum_std": float(quantum_std),
                "ensemble_mean": float(ensemble_mean),
                "ensemble_std": float(ensemble_std),
                "calibration_method": "linear_scaling"
            }
            
        except Exception as e:
            logger.warning(f"Calibration parameter computation failed: {e}")
            return {"scale_factor": 1.0, "offset": 0.0, "calibration_method": "none"}
    
    def _apply_calibration(self, raw_score: float) -> float:
        """Apply calibration transformation to raw score"""
        try:
            if not self.calibration_params:
                return raw_score
            
            scale_factor = self.calibration_params.get("scale_factor", 1.0)
            offset = self.calibration_params.get("offset", 0.0)
            
            calibrated_score = scale_factor * raw_score + offset
            return min(1.0, max(0.0, calibrated_score))
            
        except Exception as e:
            logger.warning(f"Calibration application failed: {e}")
            return raw_score
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get comprehensive status of all models"""
        return {
            "model_id": self.model_id,
            "timestamp": datetime.now().isoformat(),
            "component_models": {
                "kernel_model": {
                    "available": self.kernel_model is not None,
                    "model_type": type(self.kernel_model).__name__ if self.kernel_model else None
                },
                "qae_model": {
                    "available": self.qae_model is not None,
                    "trained": self.qae_model.is_trained if self.qae_model else False,
                    "model_info": self.qae_model.get_model_info() if self.qae_model else {}
                }
            },
            "fusion_parameters": {
                "kernel_weight": self.kernel_weight,
                "qae_weight": self.qae_weight,
                "calibrated": self.is_calibrated,
                "calibration_params": self.calibration_params
            },
            "performance_stats": {
                "total_executions": len(self.execution_history),
                "calibration_runs": len(self.calibration_history),
                "trained_users": len(self.user_training_data),
                "global_baseline_samples": len(self.global_baseline_data)
            },
            "quantum_availability": {
                "qiskit_available": QISKIT_AVAILABLE,
                "enhanced_models_available": ENHANCED_MODELS_AVAILABLE
            }
        }

# Export main class
__all__ = ['EnhancedQuantumAnomalyDetectionModel']
