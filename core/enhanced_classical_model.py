# Q-Secure Enhanced Classical Model with Security Features
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score
import pickle
import os
import hashlib
import joblib
from datetime import datetime
import logging
from typing import Dict, List, Optional, Tuple, Any

# Import security utilities
try:
    from security_utils import (
        SecurityValidator, SecurityMonitor, SecurityLevel,
        secure_transaction_evaluation, ValidationError, SecurityViolation
    )
    from enhanced_config import (
        LOW_RISK_THRESHOLD, MEDIUM_RISK_THRESHOLD,
        PRODUCTION_MODE, SecurityConfig
    )
    SECURITY_AVAILABLE = True
except ImportError:
    # Fallback for basic operation
    SECURITY_AVAILABLE = False
    LOW_RISK_THRESHOLD = 0.30
    MEDIUM_RISK_THRESHOLD = 0.70
    PRODUCTION_MODE = False

# Enhanced logging
logger = logging.getLogger('Q-Secure-Classical')

class ModelIntegrityError(Exception):
    """Exception for model integrity violations"""
    pass

class EnhancedClassicalAnomalyModel:
    """Enhanced classical anomaly detection with security features"""
    
    def __init__(self, model_id: str = None):
        self.model_id = model_id or self._generate_model_id()
        self.model = None
        self.scaler = StandardScaler()
        self.category_encoder = LabelEncoder()
        self.is_trained = False
        self.training_metadata = {}
        self.model_hash = None
        self.performance_metrics = {}
        self.feature_columns = ['amount', 'hour', 'category_encoded']
        
        # Security features
        self.training_data_hash = None
        self.creation_timestamp = datetime.now()
        self.last_validation = None
        self.security_monitor = SecurityMonitor() if SECURITY_AVAILABLE else None
        
        logger.info(f"Enhanced Classical Model initialized: {self.model_id}")
    
    def _generate_model_id(self) -> str:
        """Generate unique model identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = hashlib.md5(os.urandom(16)).hexdigest()[:8]
        return f"classical_model_{timestamp}_{random_suffix}"
    
    def _compute_data_hash(self, data: pd.DataFrame) -> str:
        """Compute hash of training data for integrity verification"""
        data_string = data.to_csv(index=False)
        return hashlib.sha256(data_string.encode()).hexdigest()
    
    def _validate_model_integrity(self) -> bool:
        """Validate model integrity and security"""
        if not self.is_trained:
            return True
        
        try:
            # Check model hash
            current_model_hash = self._compute_model_hash()
            if self.model_hash and current_model_hash != self.model_hash:
                raise ModelIntegrityError("Model hash mismatch - possible tampering detected")
            
            # Validate model performance hasn't degraded
            if self.performance_metrics:
                # Would implement performance drift detection here
                pass
            
            self.last_validation = datetime.now()
            logger.info("Model integrity validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Model integrity validation failed: {e}")
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "MODEL_INTEGRITY_FAILURE",
                    SecurityLevel.CRITICAL,
                    details={"model_id": self.model_id, "error": str(e)}
                )
            return False
    
    def _compute_model_hash(self) -> str:
        """Compute hash of model for integrity checking"""
        if not self.model:
            return ""
        
        # Serialize model parameters for hashing
        model_data = {
            'model_params': str(self.model.get_params()),
            'scaler_params': str(self.scaler.get_params()) if hasattr(self.scaler, 'get_params') else '',
            'feature_columns': str(self.feature_columns)
        }
        
        model_string = str(model_data)
        return hashlib.md5(model_string.encode()).hexdigest()
    
    def prepare_features(self, df: pd.DataFrame, validate_input: bool = True) -> pd.DataFrame:
        """Enhanced feature preparation with security validation"""
        
        if validate_input and SECURITY_AVAILABLE:
            # Validate input data
            if len(df) > SecurityConfig.MAX_REQUESTS_PER_MINUTE:
                raise SecurityViolation("Batch size exceeds security limits")
        
        try:
            # Create a copy to avoid modifying original data
            df_processed = df.copy()
            
            # Extract hour from date if available
            if 'Date' in df_processed.columns and 'hour' not in df_processed.columns:
                try:
                    df_processed['hour'] = pd.to_datetime(df_processed['Date'], errors='coerce').dt.hour
                    df_processed['hour'] = df_processed['hour'].fillna(12)  # Default to noon
                except:
                    df_processed['hour'] = 12  # Safe default
            elif 'hour' not in df_processed.columns:
                df_processed['hour'] = 12  # Default hour
            
            # Secure category encoding
            if 'Category' in df_processed.columns:
                try:
                    # Validate categories if security is available
                    if validate_input and SECURITY_AVAILABLE:
                        validator = SecurityValidator()
                        for category in df_processed['Category'].dropna():
                            validator.validate_category(str(category))
                    
                    if self.is_trained:
                        # Use existing encoder for prediction
                        try:
                            df_processed['category_encoded'] = self.category_encoder.transform(
                                df_processed['Category'].fillna('Unknown')
                            )
                        except ValueError:
                            # Handle new categories not seen during training
                            logger.warning("Unknown categories detected, using fallback encoding")
                            df_processed['category_encoded'] = 0
                    else:
                        # Fit encoder for training
                        df_processed['category_encoded'] = self.category_encoder.fit_transform(
                            df_processed['Category'].fillna('Unknown')
                        )
                except Exception as e:
                    logger.warning(f"Category encoding failed: {e}")
                    df_processed['category_encoded'] = 0
            else:
                df_processed['category_encoded'] = 0
            
            # Secure amount processing
            if 'Amount' in df_processed.columns:
                try:
                    df_processed['amount'] = pd.to_numeric(df_processed['Amount'], errors='coerce')
                    
                    # Security validation
                    if validate_input and SECURITY_AVAILABLE:
                        validator = SecurityValidator()
                        for amount in df_processed['amount'].dropna():
                            if not np.isnan(amount):
                                validator.validate_transaction_amount(amount)
                    
                    df_processed['amount'] = df_processed['amount'].fillna(0)
                    
                    # Cap extreme values for security
                    max_amount = SecurityConfig.MAX_REQUESTS_PER_MINUTE * 1000 if SECURITY_AVAILABLE else 1000000
                    df_processed['amount'] = df_processed['amount'].clip(upper=max_amount)
                    
                except Exception as e:
                    logger.warning(f"Amount processing failed: {e}")
                    df_processed['amount'] = 0
            else:
                df_processed['amount'] = 0
            
            # Select and validate feature columns
            feature_df = df_processed[['amount', 'hour', 'category_encoded']].copy()
            feature_df = feature_df.fillna(0)
            
            # Additional security checks
            if validate_input:
                # Check for potential adversarial inputs
                if (feature_df['amount'] < 0).any():
                    raise SecurityViolation("Negative amounts detected")
                
                if (feature_df['hour'] < 0).any() or (feature_df['hour'] > 23).any():
                    logger.warning("Invalid hour values detected, clamping to valid range")
                    feature_df['hour'] = feature_df['hour'].clip(0, 23)
            
            return feature_df
            
        except (ValidationError, SecurityViolation):
            raise
        except Exception as e:
            logger.error(f"Feature preparation failed: {e}")
            raise ValidationError(f"Feature preparation error: {e}")
    
    def train(self, df: pd.DataFrame, validation_split: float = 0.2) -> 'EnhancedClassicalAnomalyModel':
        """Enhanced training with security features and validation"""
        logger.info(f"Training Enhanced Classical Model {self.model_id}")
        
        try:
            # Security validation
            if SECURITY_AVAILABLE and len(df) > 100000:  # Reasonable limit
                raise SecurityViolation("Training dataset too large")
            
            # Compute data hash for integrity
            self.training_data_hash = self._compute_data_hash(df)
            
            # Prepare features
            X = self.prepare_features(df, validate_input=True)
            
            # Split for validation
            if validation_split > 0:
                X_train, X_val = train_test_split(X, test_size=validation_split, random_state=42)
            else:
                X_train, X_val = X, None
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            
            # Train Isolation Forest with enhanced parameters
            self.model = IsolationForest(
                contamination=0.1,
                random_state=42,
                n_estimators=200,  # More trees for better performance
                max_samples='auto',
                max_features=1.0,
                bootstrap=True,
                n_jobs=-1 if not PRODUCTION_MODE else 1  # Be conservative in production
            )
            
            self.model.fit(X_train_scaled)
            
            # Compute performance metrics if validation set available
            if X_val is not None:
                X_val_scaled = self.scaler.transform(X_val)
                val_scores = self.model.decision_function(X_val_scaled)
                # Since we don't have true labels, we'll use statistical measures
                self.performance_metrics = {
                    'mean_score': np.mean(val_scores),
                    'std_score': np.std(val_scores),
                    'min_score': np.min(val_scores),
                    'max_score': np.max(val_scores),
                    'training_samples': len(X_train),
                    'validation_samples': len(X_val) if X_val is not None else 0
                }
            
            # Store training metadata
            self.training_metadata = {
                'training_timestamp': datetime.now().isoformat(),
                'feature_count': len(self.feature_columns),
                'training_samples': len(X_train),
                'contamination_rate': 0.1,
                'model_version': '1.0',
                'security_validated': SECURITY_AVAILABLE
            }
            
            # Compute model hash for integrity
            self.model_hash = self._compute_model_hash()
            self.is_trained = True
            
            logger.info(f"Model training completed successfully. Hash: {self.model_hash[:16]}...")
            
            return self
            
        except Exception as e:
            logger.error(f"Model training failed: {e}")
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "MODEL_TRAINING_FAILURE",
                    SecurityLevel.HIGH,
                    details={"model_id": self.model_id, "error": str(e)}
                )
            raise
    
    @secure_transaction_evaluation
    def predict_anomaly_score(self, transaction_data: Dict[str, Any]) -> float:
        """Enhanced anomaly prediction with security validation"""
        
        # Validate model integrity
        if not self._validate_model_integrity():
            raise ModelIntegrityError("Model integrity validation failed")
        
        if not self.is_trained:
            logger.warning("Model not trained, using fallback scoring")
            return self._secure_fallback_scoring(transaction_data)
        
        try:
            # Prepare transaction data
            if isinstance(transaction_data, dict):
                df = pd.DataFrame([transaction_data])
            else:
                df = transaction_data.copy() if isinstance(transaction_data, pd.DataFrame) else pd.DataFrame([transaction_data])
            
            # Feature preparation with validation
            X = self.prepare_features(df, validate_input=True)
            X_scaled = self.scaler.transform(X)
            
            # Get anomaly score
            isolation_score = self.model.decision_function(X_scaled)[0]
            
            # Normalize score to [0, 1] range
            # Isolation Forest returns values roughly in [-0.5, 0.5] range
            # More negative = more anomalous
            normalized_score = max(0, min(1, (0.5 - isolation_score) / 1.0))
            
            # Security check - flag extremely high scores for review
            if normalized_score > 0.95 and self.security_monitor:
                self.security_monitor.log_security_event(
                    "EXTREME_ANOMALY_SCORE",
                    SecurityLevel.MEDIUM,
                    details={
                        "score": normalized_score,
                        "model_id": self.model_id,
                        "transaction": str(transaction_data)
                    }
                )
            
            return float(normalized_score)
            
        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "PREDICTION_FAILURE",
                    SecurityLevel.MEDIUM,
                    details={"error": str(e), "model_id": self.model_id}
                )
            return self._secure_fallback_scoring(transaction_data)
    
    def _secure_fallback_scoring(self, transaction_data: Dict[str, Any]) -> float:
        """Secure fallback scoring with enhanced logic"""
        try:
            if isinstance(transaction_data, dict):
                amount = float(transaction_data.get('Amount', transaction_data.get('amount', 0)))
                category = str(transaction_data.get('Category', transaction_data.get('category', 'Unknown')))
            else:
                amount = float(transaction_data.get('Amount', 0))
                category = str(transaction_data.get('Category', 'Unknown'))
            
            # Enhanced rule-based scoring
            base_score = 0.1
            
            # Amount-based scoring with more granular rules
            if amount > 100000:
                base_score += 0.6
            elif amount > 50000:
                base_score += 0.4
            elif amount > 10000:
                base_score += 0.2
            elif amount > 1000:
                base_score += 0.1
            
            # Category-based adjustments
            high_risk_categories = ['Charity & Donations', 'P2P', 'Investment', 'Cryptocurrency']
            medium_risk_categories = ['Travel', 'Business & Professional']
            
            category_lower = category.lower()
            
            for high_risk in high_risk_categories:
                if high_risk.lower() in category_lower:
                    base_score += 0.3
                    break
            else:
                for medium_risk in medium_risk_categories:
                    if medium_risk.lower() in category_lower:
                        base_score += 0.1
                        break
            
            # Time-based scoring (if available)
            if 'hour' in transaction_data or 'Date' in transaction_data:
                try:
                    if 'hour' in transaction_data:
                        hour = int(transaction_data['hour'])
                    else:
                        date_str = transaction_data['Date']
                        hour = pd.to_datetime(date_str).hour
                    
                    # Late night transactions are more suspicious
                    if hour >= 22 or hour <= 4:
                        base_score += 0.2
                except:
                    pass  # Ignore time parsing errors
            
            return min(1.0, base_score)
            
        except Exception as e:
            logger.error(f"Fallback scoring failed: {e}")
            return 0.5  # Safe default
    
    def save_model(self, filepath: str = None, encrypt: bool = False) -> str:
        """Enhanced model saving with security features"""
        
        if not filepath:
            filepath = f'{self.model_id}.pkl'
        
        try:
            model_data = {
                'model_id': self.model_id,
                'model': self.model,
                'scaler': self.scaler,
                'category_encoder': self.category_encoder,
                'is_trained': self.is_trained,
                'training_metadata': self.training_metadata,
                'model_hash': self.model_hash,
                'performance_metrics': self.performance_metrics,
                'creation_timestamp': self.creation_timestamp.isoformat(),
                'training_data_hash': self.training_data_hash,
                'security_version': '1.0'
            }
            
            if PRODUCTION_MODE:
                # Use joblib for better performance and security in production
                joblib.dump(model_data, filepath, compress=3)
            else:
                with open(filepath, 'wb') as f:
                    pickle.dump(model_data, f)
            
            logger.info(f"Model saved securely to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Model saving failed: {e}")
            raise
    
    def load_model(self, filepath: str) -> bool:
        """Enhanced model loading with security validation"""
        
        if not os.path.exists(filepath):
            logger.error(f"Model file not found: {filepath}")
            return False
        
        try:
            # Load model data
            if PRODUCTION_MODE:
                model_data = joblib.load(filepath)
            else:
                with open(filepath, 'rb') as f:
                    model_data = pickle.load(f)
            
            # Security validation
            required_fields = ['model_id', 'model', 'scaler', 'is_trained', 'model_hash']
            for field in required_fields:
                if field not in model_data:
                    raise ModelIntegrityError(f"Required field missing: {field}")
            
            # Restore model state
            self.model_id = model_data['model_id']
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.category_encoder = model_data['category_encoder']
            self.is_trained = model_data['is_trained']
            self.training_metadata = model_data.get('training_metadata', {})
            self.model_hash = model_data['model_hash']
            self.performance_metrics = model_data.get('performance_metrics', {})
            self.training_data_hash = model_data.get('training_data_hash')
            
            if 'creation_timestamp' in model_data:
                self.creation_timestamp = datetime.fromisoformat(model_data['creation_timestamp'])
            
            # Validate integrity
            if not self._validate_model_integrity():
                raise ModelIntegrityError("Loaded model failed integrity validation")
            
            logger.info(f"Model loaded successfully: {self.model_id}")
            return True
            
        except Exception as e:
            logger.error(f"Model loading failed: {e}")
            if self.security_monitor:
                self.security_monitor.log_security_event(
                    "MODEL_LOADING_FAILURE",
                    SecurityLevel.HIGH,
                    details={"filepath": filepath, "error": str(e)}
                )
            return False

def train_enhanced_classical_model(data_path: str = 'transactions_scored.csv') -> EnhancedClassicalAnomalyModel:
    """Train and return enhanced classical model with security features"""
    
    model = EnhancedClassicalAnomalyModel()
    
    try:
        df = pd.read_csv(data_path)
        logger.info(f"Loaded {len(df)} transactions for training")
        
        model.train(df)
        
        # Save model automatically in production mode
        if PRODUCTION_MODE:
            model.save_model()
        
        return model
        
    except Exception as e:
        logger.error(f"Enhanced model training failed: {e}")
        return model  # Return untrained model for fallback

if __name__ == "__main__":
    # Test the enhanced classical model
    print("🧪 Testing Enhanced Classical Model with Security Features...")
    
    model = train_enhanced_classical_model()
    
    # Test prediction with validation
    test_transaction = {
        'Amount': 5000,
        'Category': 'Personal Spending',
        'Date': '2024-08-27 14:30:00'
    }
    
    try:
        score = model.predict_anomaly_score(test_transaction)
        print(f"✅ Test transaction anomaly score: {score:.3f}")
        print(f"🔒 Model ID: {model.model_id}")
        print(f"🛡️ Security features: {'ENABLED' if SECURITY_AVAILABLE else 'DISABLED'}")
    except Exception as e:
        print(f"❌ Test failed: {e}")
