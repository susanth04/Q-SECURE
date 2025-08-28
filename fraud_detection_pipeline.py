# Q-Secure Comprehensive Fraud Detection Pipeline
# Integrating Classical ML + Quantum Autoencoder + Enhanced Quantum Deep Scan

import numpy as np
import pandas as pd
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
import json
import time

# Import all models
try:
    from core.enhanced_classical_model import EnhancedClassicalModel
    from core.quantum_autoencoder import QuantumAutoencoder
    from core.enhanced_quantum_model import EnhancedQuantumDeepScanModel
    from core.enhanced_quantum_anomaly_model import EnhancedQuantumAnomalyDetectionModel
    MODELS_AVAILABLE = True
except ImportError as e:
    print(f"Model imports failed: {e}")
    MODELS_AVAILABLE = False

logger = logging.getLogger('Q-Secure-Pipeline')

class QSecureFraudDetectionPipeline:
    """
    Comprehensive fraud detection pipeline integrating:
    1. Classical ML (Random Forest, XGBoost, etc.)
    2. Quantum Autoencoder (unsupervised anomaly detection)
    3. Enhanced Quantum Deep Scan (quantum kernel SVM)
    4. Multi-model score fusion and risk assessment
    """
    
    def __init__(self):
        self.pipeline_id = f"qsecure_pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize models
        self.classical_model = None
        self.quantum_autoencoder = None
        self.quantum_deep_scan = None
        self.quantum_anomaly_detector = None
        
        # Pipeline configuration
        self.model_weights = {
            'classical': 0.4,      # Classical ML weight
            'qae': 0.25,           # Quantum Autoencoder weight
            'quantum_kernel': 0.25, # Quantum Deep Scan weight
            'ensemble_boost': 0.1   # Ensemble agreement boost
        }
        
        # Performance tracking
        self.execution_history = []
        self.model_performance = {}
        
        # Risk thresholds
        self.risk_thresholds = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8,
            'critical': 0.95
        }
        
        self._initialize_models()
        
    def _initialize_models(self):
        """Initialize all fraud detection models"""
        try:
            print("🚀 Initializing Q-Secure Fraud Detection Pipeline...")
            
            # 1. Classical Model
            self.classical_model = EnhancedClassicalModel()
            print("✅ Classical ML Model initialized")
            
            # 2. Quantum Autoencoder
            self.quantum_autoencoder = QuantumAutoencoder(
                n_qubits=6,
                latent_qubits=2,
                circuit_depth=3
            )
            print("✅ Quantum Autoencoder initialized (6 qubits)")
            
            # 3. Enhanced Quantum Deep Scan
            self.quantum_deep_scan = EnhancedQuantumDeepScanModel(
                feature_dim=4,
                reps=2
            )
            print("✅ Enhanced Quantum Deep Scan initialized (4 qubits)")
            
            # 4. Integrated Quantum Anomaly Detector
            self.quantum_anomaly_detector = EnhancedQuantumAnomalyDetectionModel()
            print("✅ Quantum Anomaly Detector initialized")
            
            print(f"🔬 Pipeline {self.pipeline_id} ready for fraud detection!")
            
        except Exception as e:
            logger.error(f"Pipeline initialization failed: {e}")
            print(f"❌ Pipeline initialization failed: {e}")
    
    def analyze_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Complete fraud analysis pipeline for a single transaction
        
        Flow:
        Transaction → Feature Engineering → Parallel Model Analysis → Score Fusion → Risk Assessment
        """
        start_time = time.time()
        
        print(f"\n🔍 Analyzing Transaction: {transaction.get('transaction_id', 'Unknown')}")
        
        # Step 1: Feature Engineering
        features = self._extract_features(transaction)
        print(f"📊 Features extracted: {len(features)} dimensions")
        
        # Step 2: Parallel Model Analysis
        results = {
            'transaction_id': transaction.get('transaction_id'),
            'timestamp': datetime.now().isoformat(),
            'pipeline_id': self.pipeline_id,
            'models': {},
            'scores': {},
            'execution_time': 0,
            'risk_level': 'unknown',
            'final_score': 0.0,
            'recommendations': []
        }
        
        # 2a. Classical ML Analysis
        classical_result = self._run_classical_analysis(features, transaction)
        results['models']['classical'] = classical_result
        results['scores']['classical'] = classical_result.get('fraud_probability', 0.0)
        print(f"🤖 Classical Score: {results['scores']['classical']:.3f}")
        
        # 2b. Quantum Autoencoder Analysis
        qae_result = self._run_qae_analysis(features, transaction)
        results['models']['qae'] = qae_result
        results['scores']['qae'] = qae_result.get('anomaly_score', 0.0)
        print(f"🔬 QAE Anomaly Score: {results['scores']['qae']:.3f}")
        
        # 2c. Quantum Deep Scan Analysis
        quantum_result = self._run_quantum_deep_scan(features, transaction)
        results['models']['quantum_kernel'] = quantum_result
        results['scores']['quantum_kernel'] = quantum_result.get('fraud_score', 0.0)
        print(f"⚛️ Quantum Kernel Score: {results['scores']['quantum_kernel']:.3f}")
        
        # Step 3: Score Fusion
        final_score = self._fuse_scores(results['scores'])
        results['final_score'] = final_score
        print(f"🎯 Fused Score: {final_score:.3f}")
        
        # Step 4: Risk Assessment
        risk_assessment = self._assess_risk(final_score, results['models'])
        results.update(risk_assessment)
        
        # Step 5: Generate Recommendations
        recommendations = self._generate_recommendations(results)
        results['recommendations'] = recommendations
        
        results['execution_time'] = time.time() - start_time
        print(f"⏱️ Analysis completed in {results['execution_time']:.2f}s")
        print(f"🚨 Risk Level: {results['risk_level'].upper()}")
        
        # Store execution history
        self.execution_history.append(results)
        
        return results
    
    def _extract_features(self, transaction: Dict[str, Any]) -> np.ndarray:
        """Extract and normalize features for analysis"""
        try:
            # Core transaction features
            amount = float(transaction.get('amount', 0))
            merchant_risk = float(transaction.get('merchant_risk_score', 0.5))
            user_risk = float(transaction.get('user_risk_score', 0.5))
            time_risk = float(transaction.get('time_risk_factor', 0.5))
            location_risk = float(transaction.get('location_risk', 0.5))
            velocity = float(transaction.get('velocity_score', 0.5))
            
            # Normalize amount (log transform for large values)
            amount_normalized = min(np.log10(max(amount, 1)) / 6, 1.0)
            
            # Create feature vector
            features = np.array([
                amount_normalized,
                merchant_risk,
                user_risk,
                time_risk,
                location_risk,
                velocity
            ])
            
            return features
            
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return np.array([0.5] * 6)  # Default neutral features
    
    def _run_classical_analysis(self, features: np.ndarray, transaction: Dict) -> Dict[str, Any]:
        """Run classical ML analysis"""
        try:
            if self.classical_model:
                result = self.classical_model.predict_fraud_risk(transaction)
                return {
                    'model_type': 'classical_ml',
                    'fraud_probability': result.get('fraud_probability', 0.0),
                    'confidence': result.get('confidence', 0.0),
                    'algorithm_used': result.get('algorithm_used', 'ensemble'),
                    'execution_time': result.get('execution_time', 0.0)
                }
            else:
                return {'model_type': 'classical_ml', 'fraud_probability': 0.0, 'error': 'Model not available'}
        except Exception as e:
            logger.error(f"Classical analysis failed: {e}")
            return {'model_type': 'classical_ml', 'fraud_probability': 0.0, 'error': str(e)}
    
    def _run_qae_analysis(self, features: np.ndarray, transaction: Dict) -> Dict[str, Any]:
        """Run Quantum Autoencoder anomaly detection"""
        try:
            if self.quantum_autoencoder:
                # QAE expects transaction dict for processing
                qae_result = self.quantum_autoencoder.detect_anomaly(transaction)
                return {
                    'model_type': 'quantum_autoencoder',
                    'anomaly_score': qae_result.get('anomaly_score', 0.0),
                    'reconstruction_fidelity': qae_result.get('reconstruction_fidelity', 1.0),
                    'quantum_state_info': qae_result.get('quantum_state_info', {}),
                    'qubits_used': 6,
                    'circuit_depth': qae_result.get('circuit_depth', 3)
                }
            else:
                return {'model_type': 'quantum_autoencoder', 'anomaly_score': 0.0, 'error': 'QAE not available'}
        except Exception as e:
            logger.error(f"QAE analysis failed: {e}")
            return {'model_type': 'quantum_autoencoder', 'anomaly_score': 0.0, 'error': str(e)}
    
    def _run_quantum_deep_scan(self, features: np.ndarray, transaction: Dict) -> Dict[str, Any]:
        """Run Enhanced Quantum Deep Scan"""
        try:
            if self.quantum_deep_scan:
                # Use first 4 features for quantum kernel (qubit limitation)
                quantum_features = features[:4]
                scan_result = self.quantum_deep_scan.predict_fraud(transaction)
                return {
                    'model_type': 'quantum_kernel_svm',
                    'fraud_score': scan_result.get('fraud_probability', 0.0),
                    'quantum_kernel_similarity': scan_result.get('kernel_similarity', 0.0),
                    'quantum_state_vector': scan_result.get('state_vector_info', {}),
                    'qubits_used': 4,
                    'entanglement_measure': scan_result.get('entanglement_measure', 0.0)
                }
            else:
                return {'model_type': 'quantum_kernel_svm', 'fraud_score': 0.0, 'error': 'Quantum scan not available'}
        except Exception as e:
            logger.error(f"Quantum deep scan failed: {e}")
            return {'model_type': 'quantum_kernel_svm', 'fraud_score': 0.0, 'error': str(e)}
    
    def _fuse_scores(self, scores: Dict[str, float]) -> float:
        """Fuse scores from multiple models using weighted ensemble"""
        try:
            classical_score = scores.get('classical', 0.0)
            qae_score = scores.get('qae', 0.0)
            quantum_score = scores.get('quantum_kernel', 0.0)
            
            # Weighted combination
            fused_score = (
                classical_score * self.model_weights['classical'] +
                qae_score * self.model_weights['qae'] +
                quantum_score * self.model_weights['quantum_kernel']
            )
            
            # Ensemble agreement boost
            agreement_scores = [classical_score, qae_score, quantum_score]
            high_agreement = sum(1 for s in agreement_scores if s > 0.7)
            
            if high_agreement >= 2:  # At least 2 models agree on high risk
                fused_score += self.model_weights['ensemble_boost']
            
            return min(fused_score, 1.0)  # Cap at 1.0
            
        except Exception as e:
            logger.error(f"Score fusion failed: {e}")
            return 0.5  # Default medium risk
    
    def _assess_risk(self, final_score: float, model_results: Dict) -> Dict[str, Any]:
        """Assess overall risk level and generate insights"""
        # Determine risk level
        if final_score >= self.risk_thresholds['critical']:
            risk_level = 'critical'
        elif final_score >= self.risk_thresholds['high']:
            risk_level = 'high'
        elif final_score >= self.risk_thresholds['medium']:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        # Generate insights
        insights = []
        
        # Check for quantum vs classical disagreement
        classical_score = model_results.get('classical', {}).get('fraud_probability', 0)
        qae_score = model_results.get('qae', {}).get('anomaly_score', 0)
        quantum_score = model_results.get('quantum_kernel', {}).get('fraud_score', 0)
        
        if abs(classical_score - quantum_score) > 0.3:
            insights.append("Significant disagreement between classical and quantum models")
        
        if qae_score > 0.8:
            insights.append("High anomaly detected by quantum autoencoder")
        
        if quantum_score > 0.8:
            insights.append("Quantum kernel detected strong fraud patterns")
        
        return {
            'risk_level': risk_level,
            'confidence': min(final_score * 1.2, 1.0),
            'insights': insights
        }
    
    def _generate_recommendations(self, analysis_result: Dict) -> List[str]:
        """Generate actionable recommendations based on analysis"""
        recommendations = []
        risk_level = analysis_result['risk_level']
        final_score = analysis_result['final_score']
        
        if risk_level == 'critical':
            recommendations.extend([
                "🚨 IMMEDIATE ACTION: Block transaction",
                "🔒 Freeze account temporarily",
                "📞 Contact customer for verification",
                "🔍 Trigger detailed investigation"
            ])
        elif risk_level == 'high':
            recommendations.extend([
                "⚠️ Require additional authentication",
                "🔐 Apply enhanced monitoring",
                "📋 Request transaction verification"
            ])
        elif risk_level == 'medium':
            recommendations.extend([
                "📊 Apply enhanced monitoring",
                "🔍 Log for pattern analysis"
            ])
        else:
            recommendations.append("✅ Proceed with normal processing")
        
        # Add quantum-specific insights
        qae_score = analysis_result['scores'].get('qae', 0)
        if qae_score > 0.7:
            recommendations.append("🔬 Quantum anomaly detected - unusual transaction pattern")
        
        return recommendations
    
    def batch_analyze(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze multiple transactions in batch"""
        print(f"\n🔄 Starting batch analysis of {len(transactions)} transactions...")
        
        results = []
        for i, transaction in enumerate(transactions, 1):
            print(f"\n--- Transaction {i}/{len(transactions)} ---")
            result = self.analyze_transaction(transaction)
            results.append(result)
        
        # Generate batch summary
        batch_summary = self._generate_batch_summary(results)
        print(f"\n📊 Batch Analysis Summary:")
        print(f"   Critical Risk: {batch_summary['critical_count']}")
        print(f"   High Risk: {batch_summary['high_count']}")
        print(f"   Medium Risk: {batch_summary['medium_count']}")
        print(f"   Low Risk: {batch_summary['low_count']}")
        print(f"   Average Score: {batch_summary['average_score']:.3f}")
        
        return results
    
    def _generate_batch_summary(self, results: List[Dict]) -> Dict[str, Any]:
        """Generate summary statistics for batch analysis"""
        risk_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        scores = []
        
        for result in results:
            risk_level = result.get('risk_level', 'low')
            risk_counts[risk_level] += 1
            scores.append(result.get('final_score', 0.0))
        
        return {
            'total_transactions': len(results),
            'critical_count': risk_counts['critical'],
            'high_count': risk_counts['high'],
            'medium_count': risk_counts['medium'],
            'low_count': risk_counts['low'],
            'average_score': np.mean(scores) if scores else 0.0,
            'max_score': max(scores) if scores else 0.0,
            'fraud_rate': (risk_counts['critical'] + risk_counts['high']) / len(results) if results else 0.0
        }
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """Get current pipeline status and performance metrics"""
        return {
            'pipeline_id': self.pipeline_id,
            'models_available': {
                'classical': self.classical_model is not None,
                'quantum_autoencoder': self.quantum_autoencoder is not None,
                'quantum_deep_scan': self.quantum_deep_scan is not None
            },
            'total_analyses': len(self.execution_history),
            'model_weights': self.model_weights,
            'risk_thresholds': self.risk_thresholds,
            'recent_performance': self._get_recent_performance()
        }
    
    def _get_recent_performance(self) -> Dict[str, Any]:
        """Get performance metrics from recent executions"""
        if not self.execution_history:
            return {}
        
        recent_results = self.execution_history[-10:]  # Last 10 analyses
        
        avg_execution_time = np.mean([r['execution_time'] for r in recent_results])
        avg_score = np.mean([r['final_score'] for r in recent_results])
        
        risk_distribution = {}
        for result in recent_results:
            risk_level = result['risk_level']
            risk_distribution[risk_level] = risk_distribution.get(risk_level, 0) + 1
        
        return {
            'average_execution_time': avg_execution_time,
            'average_score': avg_score,
            'risk_distribution': risk_distribution
        }

# Demo function to test the pipeline
def demo_pipeline():
    """Demonstrate the Q-Secure fraud detection pipeline"""
    print("🚀 Q-Secure Fraud Detection Pipeline Demo")
    print("=" * 50)
    
    # Initialize pipeline
    pipeline = QSecureFraudDetectionPipeline()
    
    # Sample transactions for testing
    test_transactions = [
        {
            'transaction_id': 'TXN_001',
            'amount': 1500.00,
            'merchant_risk_score': 0.2,
            'user_risk_score': 0.1,
            'time_risk_factor': 0.3,
            'location_risk': 0.1,
            'velocity_score': 0.2
        },
        {
            'transaction_id': 'TXN_002',
            'amount': 50000.00,
            'merchant_risk_score': 0.8,
            'user_risk_score': 0.9,
            'time_risk_factor': 0.9,
            'location_risk': 0.8,
            'velocity_score': 0.9
        },
        {
            'transaction_id': 'TXN_003',
            'amount': 25.00,
            'merchant_risk_score': 0.1,
            'user_risk_score': 0.1,
            'time_risk_factor': 0.2,
            'location_risk': 0.1,
            'velocity_score': 0.1
        }
    ]
    
    # Run batch analysis
    results = pipeline.batch_analyze(test_transactions)
    
    # Display pipeline status
    status = pipeline.get_pipeline_status()
    print(f"\n📊 Pipeline Status: {json.dumps(status, indent=2)}")
    
    return pipeline, results

if __name__ == "__main__":
    demo_pipeline()
