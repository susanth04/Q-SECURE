# Q-Secure Classical Anomaly Detection Model
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import pickle
import os
from config import CLASSICAL_MODEL_FEATURES, ISOLATION_FOREST_CONTAMINATION

class ClassicalAnomalyModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.category_encoder = LabelEncoder()
        self.is_trained = False
        self.feature_columns = CLASSICAL_MODEL_FEATURES
        
    def prepare_features(self, df):
        """Prepare features for the classical model"""
        # Extract hour from date if needed
        if 'Date' in df.columns and 'hour' not in df.columns:
            df['hour'] = pd.to_datetime(df['Date'], errors='coerce').dt.hour
            df['hour'] = df['hour'].fillna(12)  # Default to noon if parsing fails
        
        # Encode categories
        if 'Category' in df.columns:
            try:
                df['category_encoded'] = self.category_encoder.fit_transform(df['Category'].fillna('Unknown'))
            except:
                df['category_encoded'] = 0
        
        # Ensure amount is numeric
        if 'Amount' in df.columns:
            df['amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
        
        # Select only the features we need
        feature_df = df[['amount', 'hour', 'category_encoded']].copy()
        feature_df = feature_df.fillna(0)
        
        return feature_df
    
    def train(self, df):
        """Train the classical anomaly detection model"""
        print("🔧 Training Classical Anomaly Model...")
        
        # Prepare features
        X = self.prepare_features(df)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Isolation Forest
        self.model = IsolationForest(
            contamination=ISOLATION_FOREST_CONTAMINATION,
            random_state=42,
            n_estimators=100
        )
        
        self.model.fit(X_scaled)
        self.is_trained = True
        
        print(f"✅ Classical model trained on {len(X)} transactions")
        return self
    
    def predict_anomaly_score(self, transaction_data):
        """
        Predict anomaly score for a single transaction
        Returns: float between 0 (normal) and 1 (anomalous)
        """
        if not self.is_trained:
            print("⚠ Model not trained, using fallback scoring...")
            return self._fallback_scoring(transaction_data)
        
        try:
            # Prepare features for single transaction
            if isinstance(transaction_data, dict):
                df = pd.DataFrame([transaction_data])
            else:
                df = pd.DataFrame([transaction_data]) if not isinstance(transaction_data, pd.DataFrame) else transaction_data
            
            X = self.prepare_features(df)
            X_scaled = self.scaler.transform(X)
            
            # Get anomaly score (convert from [-1, 1] to [0, 1])
            isolation_score = self.model.decision_function(X_scaled)[0]
            # Normalize: more negative = more anomalous
            normalized_score = max(0, min(1, (1 - isolation_score) / 2))
            
            return normalized_score
            
        except Exception as e:
            print(f"⚠ Error in classical prediction: {e}")
            return self._fallback_scoring(transaction_data)
    
    def _fallback_scoring(self, transaction_data):
        """Fallback scoring when model is not available"""
        try:
            amount = float(transaction_data.get('Amount', 0) if isinstance(transaction_data, dict) 
                          else transaction_data['Amount'].iloc[0] if isinstance(transaction_data, pd.DataFrame)
                          else 0)
            
            # Simple rule-based scoring
            if amount > 50000:
                return 0.8
            elif amount > 10000:
                return 0.4
            elif amount > 1000:
                return 0.2
            else:
                return 0.1
                
        except:
            return 0.3  # Default medium risk
    
    def save_model(self, filepath='classical_model.pkl'):
        """Save trained model to file"""
        if self.is_trained:
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'category_encoder': self.category_encoder,
                'is_trained': self.is_trained
            }
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            print(f"✅ Classical model saved to {filepath}")
    
    def load_model(self, filepath='classical_model.pkl'):
        """Load trained model from file"""
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.category_encoder = model_data['category_encoder']
            self.is_trained = model_data['is_trained']
            print(f"✅ Classical model loaded from {filepath}")
            return True
        return False

def train_classical_model(data_path='transactions_scored.csv'):
    """Convenience function to train and return classical model"""
    model = ClassicalAnomalyModel()
    
    # Load data
    try:
        df = pd.read_csv(data_path)
        model.train(df)
        return model
    except Exception as e:
        print(f"⚠ Error loading data from {data_path}: {e}")
        print("Creating untrained model for fallback scoring...")
        return model

if __name__ == "__main__":
    # Test the classical model
    model = train_classical_model()
    
    # Test prediction
    test_transaction = {
        'Amount': 5000,
        'Category': 'Personal Spending',
        'Date': '2024-08-27 14:30:00'
    }
    
    score = model.predict_anomaly_score(test_transaction)
    print(f"Test transaction anomaly score: {score:.3f}")
