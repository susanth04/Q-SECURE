# Q-Secure Pipeline Demo Script
# Test the complete fraud detection pipeline

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fraud_detection_pipeline import QSecureFraudDetectionPipeline
import json
import time

def run_pipeline_demo():
    """
    Run comprehensive demo of Q-Secure fraud detection pipeline
    """
    print("🚀 Q-SECURE FRAUD DETECTION PIPELINE DEMO")
    print("=" * 60)
    
    # Initialize the pipeline
    print("\n🔧 Initializing Pipeline...")
    pipeline = QSecureFraudDetectionPipeline()
    
    # Check pipeline status
    status = pipeline.get_pipeline_status()
    print(f"\n📊 Pipeline Status:")
    print(f"   Classical Model: {'✅' if status['models_available']['classical'] else '❌'}")
    print(f"   Quantum Autoencoder: {'✅' if status['models_available']['quantum_autoencoder'] else '❌'}")
    print(f"   Quantum Deep Scan: {'✅' if status['models_available']['quantum_deep_scan'] else '❌'}")
    
    # Test transactions with different risk profiles
    test_transactions = [
        {
            'transaction_id': 'NORMAL_001',
            'amount': 85.50,
            'merchant_risk_score': 0.1,
            'user_risk_score': 0.1,
            'time_risk_factor': 0.2,
            'location_risk': 0.1,
            'velocity_score': 0.1,
            'description': 'Normal grocery purchase'
        },
        {
            'transaction_id': 'SUSPICIOUS_002', 
            'amount': 5000.00,
            'merchant_risk_score': 0.6,
            'user_risk_score': 0.4,
            'time_risk_factor': 0.7,
            'location_risk': 0.5,
            'velocity_score': 0.6,
            'description': 'Large purchase at medium-risk merchant'
        },
        {
            'transaction_id': 'FRAUD_003',
            'amount': 25000.00,
            'merchant_risk_score': 0.9,
            'user_risk_score': 0.8,
            'time_risk_factor': 0.95,
            'location_risk': 0.9,
            'velocity_score': 0.95,
            'description': 'High-risk transaction - likely fraud'
        },
        {
            'transaction_id': 'MICRO_004',
            'amount': 1.99,
            'merchant_risk_score': 0.8,
            'user_risk_score': 0.2,
            'time_risk_factor': 0.3,
            'location_risk': 0.1,
            'velocity_score': 0.2,
            'description': 'Micro-transaction at high-risk merchant'
        },
        {
            'transaction_id': 'VELOCITY_005',
            'amount': 150.00,
            'merchant_risk_score': 0.2,
            'user_risk_score': 0.3,
            'time_risk_factor': 0.4,
            'location_risk': 0.2,
            'velocity_score': 0.9,
            'description': 'Normal amount but high velocity pattern'
        }
    ]
    
    print(f"\n🔍 Testing {len(test_transactions)} transactions...")
    print("=" * 60)
    
    # Analyze each transaction
    results = []
    for i, transaction in enumerate(test_transactions, 1):
        print(f"\n📋 Transaction {i}: {transaction['description']}")
        print(f"   ID: {transaction['transaction_id']}")
        print(f"   Amount: ${transaction['amount']:,.2f}")
        
        # Run analysis
        result = pipeline.analyze_transaction(transaction)
        results.append(result)
        
        # Display results
        print(f"\n   🎯 RESULTS:")
        print(f"   Final Score: {result['final_score']:.3f}")
        print(f"   Risk Level: {result['risk_level'].upper()}")
        
        # Model breakdown
        if 'scores' in result:
            print(f"   📊 Model Scores:")
            for model, score in result['scores'].items():
                print(f"      {model}: {score:.3f}")
        
        # Recommendations
        if result['recommendations']:
            print(f"   💡 Recommendations:")
            for rec in result['recommendations'][:3]:  # Show top 3
                print(f"      {rec}")
        
        print(f"   ⏱️ Execution Time: {result['execution_time']:.2f}s")
        
        # Add separator
        if i < len(test_transactions):
            print("   " + "-" * 50)
        
        # Small delay for demo effect
        time.sleep(0.5)
    
    # Generate summary
    print("\n" + "=" * 60)
    print("📊 BATCH ANALYSIS SUMMARY")
    print("=" * 60)
    
    risk_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    total_score = 0
    total_time = 0
    
    for result in results:
        risk_counts[result['risk_level']] += 1
        total_score += result['final_score']
        total_time += result['execution_time']
    
    print(f"Total Transactions: {len(results)}")
    print(f"Average Score: {total_score/len(results):.3f}")
    print(f"Average Processing Time: {total_time/len(results):.2f}s")
    print(f"Total Processing Time: {total_time:.2f}s")
    
    print(f"\n🚨 Risk Distribution:")
    print(f"   Critical: {risk_counts['critical']} ({risk_counts['critical']/len(results)*100:.1f}%)")
    print(f"   High:     {risk_counts['high']} ({risk_counts['high']/len(results)*100:.1f}%)")
    print(f"   Medium:   {risk_counts['medium']} ({risk_counts['medium']/len(results)*100:.1f}%)")
    print(f"   Low:      {risk_counts['low']} ({risk_counts['low']/len(results)*100:.1f}%)")
    
    # Model performance comparison
    print(f"\n🔬 Model Performance Analysis:")
    classical_scores = [r['scores'].get('classical', 0) for r in results]
    qae_scores = [r['scores'].get('qae', 0) for r in results]
    quantum_scores = [r['scores'].get('quantum_kernel', 0) for r in results]
    
    print(f"   Classical Average: {sum(classical_scores)/len(classical_scores):.3f}")
    print(f"   QAE Average: {sum(qae_scores)/len(qae_scores):.3f}")
    print(f"   Quantum Kernel Average: {sum(quantum_scores)/len(quantum_scores):.3f}")
    
    # Save results to file
    output_file = "demo_results.json"
    with open(output_file, 'w') as f:
        json.dump({
            'demo_timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'pipeline_id': pipeline.pipeline_id,
            'results': results,
            'summary': {
                'total_transactions': len(results),
                'average_score': total_score/len(results),
                'average_time': total_time/len(results),
                'risk_distribution': risk_counts
            }
        }, f, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")
    print(f"🎉 Demo completed successfully!")
    
    return pipeline, results

def demonstrate_quantum_features():
    """
    Demonstrate specific quantum features
    """
    print("\n" + "=" * 60)
    print("🔬 QUANTUM FEATURES DEMONSTRATION")
    print("=" * 60)
    
    print("\n🎭 Quantum Model Specifications:")
    print("   📊 Quantum Autoencoder:")
    print("      • 6 qubits total (4 feature + 2 latent)")
    print("      • 3-layer circuit depth")
    print("      • Variational encoder/decoder")
    print("      • Fidelity-based anomaly detection")
    
    print("\n   ⚛️ Enhanced Quantum Deep Scan:")
    print("      • 4 qubits for feature mapping")
    print("      • ZZ Feature Map with entanglement")
    print("      • Quantum kernel SVM classification")
    print("      • State vector similarity analysis")
    
    print("\n   🔍 Ensemble Quantum Anomaly Detector:")
    print("      • Combines QAE + Quantum Kernel")
    print("      • User-specific quantum baselines")
    print("      • Score fusion and calibration")
    print("      • Adaptive threshold learning")
    
    print("\n⚡ Quantum Advantages:")
    print("   • Parallel pattern processing via superposition")
    print("   • Non-linear feature mapping through entanglement")
    print("   • Quantum interference for correlation detection")
    print("   • Exponential feature space exploration")
    print("   • Noise-resistant quantum error correction")

if __name__ == "__main__":
    # Run the complete demo
    pipeline, results = run_pipeline_demo()
    
    # Demonstrate quantum features
    demonstrate_quantum_features()
    
    print(f"\n✨ Q-Secure Pipeline Demo Complete!")
    print(f"   Pipeline ID: {pipeline.pipeline_id}")
    print(f"   Transactions Processed: {len(results)}")
    print(f"   Models Available: Classical + 2 Quantum Models")
    print(f"   Total Qubits Used: 6 (QAE) + 4 (Deep Scan) = 10 qubits")
