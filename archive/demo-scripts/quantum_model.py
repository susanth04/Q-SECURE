# Q-Secure Quantum Deep Scan (QDS) Module
import numpy as np
import pandas as pd
from config import QUANTUM_FEATURE_DIM, QUANTUM_REPS, QUANTUM_SAMPLES

# Qiskit imports - will handle gracefully if not installed
try:
    from qiskit import QuantumCircuit
    from qiskit_machine_learning.kernels import FidelityQuantumKernel
    from qiskit.circuit.library import ZZFeatureMap
    from qiskit_aer import AerSimulator
    from sklearn.svm import SVC
    QISKIT_AVAILABLE = True
    print("✅ Qiskit successfully imported for Quantum Deep Scan")
except ImportError as e:
    print(f"⚠ Qiskit not available: {e}")
    print("🔄 Quantum Deep Scan will use classical fallback")
    QISKIT_AVAILABLE = False

class QuantumDeepScanModel:
    def __init__(self):
        self.quantum_kernel = None
        self.svm_model = None
        self.is_trained = False
        self.feature_dim = QUANTUM_FEATURE_DIM
        self.reps = QUANTUM_REPS
        
        if QISKIT_AVAILABLE:
            self._initialize_quantum_components()
        
    def _initialize_quantum_components(self):
        """Initialize quantum components if Qiskit is available"""
        try:
            # Create ZZ Feature Map
            feature_map = ZZFeatureMap(
                feature_dimension=self.feature_dim,
                reps=self.reps,
                entanglement='linear'
            )
            
            # Create Quantum Kernel using Aer simulator
            simulator = AerSimulator()
            self.quantum_kernel = FidelityQuantumKernel(
                feature_map=feature_map,
                backend=simulator
            )
            
            print(f"🔬 Quantum kernel initialized with {self.feature_dim}D feature map")
            
        except Exception as e:
            print(f"⚠ Error initializing quantum components: {e}")
            global QISKIT_AVAILABLE
            QISKIT_AVAILABLE = False
    
    def _prepare_quantum_features(self, transaction_data, user_history):
        """
        Prepare features for quantum processing
        Extract 2D features: [normalized_amount, behavioral_score]
        """
        try:
            # Extract transaction amount
            if isinstance(transaction_data, dict):
                amount = float(transaction_data.get('Amount', 0))
                category = transaction_data.get('Category', 'Unknown')
            else:
                amount = float(transaction_data['Amount'].iloc[0])
                category = transaction_data['Category'].iloc[0]
            
            # Normalize amount (log scale to handle wide range)
            normalized_amount = min(1.0, np.log10(max(1, amount)) / 6)  # Scale to [0,1]
            
            # Calculate behavioral score based on user history
            behavioral_score = self._calculate_behavioral_deviation(category, user_history)
            
            # Return 2D feature vector for quantum processing
            return np.array([normalized_amount, behavioral_score])
            
        except Exception as e:
            print(f"⚠ Error preparing quantum features: {e}")
            return np.array([0.5, 0.5])  # Default middle values
    
    def _calculate_behavioral_deviation(self, transaction_category, user_history):
        """
        Calculate behavioral deviation score based on user's historical patterns
        Returns: float between 0 (normal) and 1 (highly unusual)
        """
        try:
            if not user_history or len(user_history) == 0:
                return 0.8  # High uncertainty for new users
            
            # Extract categories from user history
            if isinstance(user_history, list):
                historical_categories = [t.get('Category', 'Unknown') for t in user_history]
            else:
                historical_categories = user_history['Category'].tolist()
            
            # Calculate category frequency
            category_counts = {}
            for cat in historical_categories:
                category_counts[cat] = category_counts.get(cat, 0) + 1
            
            total_transactions = len(historical_categories)
            current_category_freq = category_counts.get(transaction_category, 0) / total_transactions
            
            # Behavioral deviation: inverse of frequency
            if current_category_freq == 0:
                return 1.0  # Never seen this category before
            elif current_category_freq < 0.05:  # Less than 5% of transactions
                return 0.8
            elif current_category_freq < 0.2:   # Less than 20% of transactions
                return 0.4
            else:
                return 0.1  # Common category for this user
                
        except Exception as e:
            print(f"⚠ Error calculating behavioral deviation: {e}")
            return 0.5  # Default medium deviation
    
    def get_quantum_deep_scan_score(self, new_transaction, user_transaction_history):
        """
        Main function for Quantum Deep Scan
        Args:
            new_transaction: dict or DataFrame with transaction details
            user_transaction_history: list of dicts or DataFrame with user's past transactions
        Returns:
            float: anomaly score between 0 (normal) and 1 (anomalous)
        """
        print("🔬 Initiating Quantum Deep Scan...")
        
        if not QISKIT_AVAILABLE:
            return self._classical_fallback_scan(new_transaction, user_transaction_history)
        
        try:
            # Prepare quantum features
            quantum_features = self._prepare_quantum_features(new_transaction, user_transaction_history)
            
            # If no pre-trained model, use quantum similarity scoring
            if not self.is_trained:
                return self._quantum_similarity_scoring(quantum_features, user_transaction_history)
            
            # Use trained quantum SVM (if available)
            prediction = self.svm_model.predict([quantum_features])
            decision_function = self.svm_model.decision_function([quantum_features])
            
            # Convert decision function to probability-like score
            anomaly_score = 1 / (1 + np.exp(-decision_function[0]))  # Sigmoid transformation
            
            print(f"🔬 Quantum Deep Scan completed: {anomaly_score:.3f}")
            return float(anomaly_score)
            
        except Exception as e:
            print(f"⚠ Error in Quantum Deep Scan: {e}")
            return self._classical_fallback_scan(new_transaction, user_transaction_history)
    
    def _quantum_similarity_scoring(self, quantum_features, user_history):
        """
        Use quantum kernel for similarity-based scoring without training
        """
        try:
            if not user_history or len(user_history) == 0:
                return 0.7  # High uncertainty for new users
            
            # Sample a few recent transactions for comparison
            recent_count = min(5, len(user_history))
            if isinstance(user_history, list):
                recent_transactions = user_history[-recent_count:]
            else:
                recent_transactions = user_history.tail(recent_count)
            
            # Prepare features for recent transactions
            historical_features = []
            for hist_transaction in (recent_transactions if isinstance(recent_transactions, list) 
                                   else recent_transactions.to_dict('records')):
                hist_features = self._prepare_quantum_features(hist_transaction, [])
                historical_features.append(hist_features)
            
            if len(historical_features) == 0:
                return 0.7
            
            # Calculate quantum kernel similarities
            similarities = []
            for hist_features in historical_features:
                # Create quantum feature vectors
                X = np.array([quantum_features, hist_features])
                
                # Compute quantum kernel matrix
                kernel_matrix = self.quantum_kernel.evaluate(X)
                similarity = kernel_matrix[0, 1]  # Cross-similarity
                similarities.append(similarity)
            
            # Average similarity
            avg_similarity = np.mean(similarities)
            
            # Convert similarity to anomaly score (inverse relationship)
            anomaly_score = 1 - avg_similarity
            
            print(f"🔬 Quantum similarity score: {avg_similarity:.3f} → anomaly: {anomaly_score:.3f}")
            return float(anomaly_score)
            
        except Exception as e:
            print(f"⚠ Error in quantum similarity scoring: {e}")
            return 0.5
    
    def _classical_fallback_scan(self, new_transaction, user_transaction_history):
        """
        Fallback classical deep scan when quantum is not available
        """
        print("🔄 Using classical fallback for deep scan...")
        
        try:
            # Extract transaction details
            if isinstance(new_transaction, dict):
                amount = float(new_transaction.get('Amount', 0))
                category = new_transaction.get('Category', 'Unknown')
            else:
                amount = float(new_transaction['Amount'].iloc[0])
                category = new_transaction['Category'].iloc[0]
            
            # Behavioral analysis
            behavioral_score = self._calculate_behavioral_deviation(category, user_transaction_history)
            
            # Amount-based scoring
            if amount > 100000:
                amount_score = 0.9
            elif amount > 50000:
                amount_score = 0.7
            elif amount > 10000:
                amount_score = 0.4
            else:
                amount_score = 0.1
            
            # Combined score
            combined_score = 0.6 * behavioral_score + 0.4 * amount_score
            
            print(f"🔄 Classical deep scan: behavioral={behavioral_score:.3f}, amount={amount_score:.3f} → {combined_score:.3f}")
            return float(min(1.0, combined_score))
            
        except Exception as e:
            print(f"⚠ Error in classical fallback: {e}")
            return 0.6  # Default medium-high risk
    
    def train_quantum_model(self, training_data, labels):
        """
        Train quantum SVM model (optional - can work without training)
        """
        if not QISKIT_AVAILABLE:
            print("⚠ Cannot train quantum model - Qiskit not available")
            return False
        
        try:
            print("🔬 Training Quantum SVM model...")
            
            # Prepare quantum features for training data
            quantum_features = []
            for transaction in training_data:
                features = self._prepare_quantum_features(transaction, [])
                quantum_features.append(features)
            
            X = np.array(quantum_features)
            y = np.array(labels)
            
            # Create and train Quantum SVM
            self.svm_model = SVC(kernel=self.quantum_kernel.evaluate, probability=True)
            self.svm_model.fit(X, y)
            
            self.is_trained = True
            print("✅ Quantum SVM model trained successfully")
            return True
            
        except Exception as e:
            print(f"⚠ Error training quantum model: {e}")
            return False

# Main function for easy import
def get_quantum_deep_scan_score(new_transaction, user_transaction_history):
    """
    Convenience function for quantum deep scan
    """
    qds_model = QuantumDeepScanModel()
    return qds_model.get_quantum_deep_scan_score(new_transaction, user_transaction_history)

if __name__ == "__main__":
    # Test the quantum model
    print("🧪 Testing Quantum Deep Scan Model...")
    
    # Sample test data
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
    
    score = get_quantum_deep_scan_score(test_transaction, test_history)
    print(f"🔬 Test Quantum Deep Scan Score: {score:.3f}")
