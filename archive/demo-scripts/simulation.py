# Q-Secure Live Transaction Monitoring Simulation
import pandas as pd
import numpy as np
from datetime import datetime
import json

# Import Q-Secure modules
from config import (
    LOW_RISK_THRESHOLD, MEDIUM_RISK_THRESHOLD, ECS_PENALTY,
    RISK_APPROVED, RISK_ESCALATED, RISK_FLAGGED,
    VERBOSE, LOG_DECISIONS
)

try:
    from classical_model import ClassicalAnomalyModel, train_classical_model
    CLASSICAL_AVAILABLE = True
except ImportError as e:
    print(f"⚠ Classical model not available: {e}")
    CLASSICAL_AVAILABLE = False

try:
    from quantum_model import get_quantum_deep_scan_score
    QUANTUM_AVAILABLE = True
except ImportError as e:
    print(f"⚠ Quantum model not available: {e}")
    QUANTUM_AVAILABLE = False

class QSecureFraudDetector:
    def __init__(self):
        self.classical_model = None
        self.score_map = {}
        self.user_ecs_cache = {}  # Cache Expected Category Sets per user
        self.decision_log = []
        
        print("🚀 Q-Secure Fraud Detection System Initializing...")
        self._load_score_map()
        self._initialize_classical_model()
        
    def _load_score_map(self):
        """Load inherent anomaly scores from score_map.csv"""
        try:
            score_df = pd.read_csv('score_map.csv')
            
            # Create mapping from Category -> Anomaly Score
            for _, row in score_df.iterrows():
                category = row['Category']
                subdivision = row['Subdivision'] if 'Subdivision' in row else category
                score = row['Anomaly Score'] if pd.notna(row['Anomaly Score']) else 0.3
                
                # Use subdivision as primary key, category as fallback
                self.score_map[subdivision] = score
                if category not in self.score_map:
                    self.score_map[category] = score
            
            print(f"✅ Loaded {len(self.score_map)} inherent anomaly scores")
            
        except Exception as e:
            print(f"⚠ Error loading score map: {e}")
            print("🔄 Using default scoring...")
            self._create_default_score_map()
    
    def _create_default_score_map(self):
        """Create default score mapping if file not available"""
        self.score_map = {
            'Charity & Donations': 0.8,
            'Travel': 0.6,
            'P2P (Peer-to-Peer)': 0.7,
            'Business & Professional': 0.5,
            'Personal Spending': 0.2,
            'Food & Dining': 0.1,
            'Household & Utilities': 0.1,
            'Government & Civic': 0.2,
            'Subscriptions & Entertainment': 0.1,
            'Unknown': 0.5
        }
    
    def _initialize_classical_model(self):
        """Initialize and train classical model"""
        if CLASSICAL_AVAILABLE:
            try:
                self.classical_model = train_classical_model('transactions_scored.csv')
                print("✅ Classical model ready")
            except Exception as e:
                print(f"⚠ Error initializing classical model: {e}")
                self.classical_model = None
        else:
            print("⚠ Classical model not available - using rule-based fallback")
    
    def _get_inherent_score(self, transaction):
        """Get inherent anomaly score from score map"""
        # Try subdivision first, then category, then default
        subdivision = transaction.get('Subdivision', '')
        category = transaction.get('Category', '')
        
        if subdivision and subdivision in self.score_map:
            return self.score_map[subdivision]
        elif category and category in self.score_map:
            return self.score_map[category]
        else:
            return 0.3  # Default medium risk
    
    def _build_user_ecs(self, user_id, user_history):
        """
        Build Expected Category Set (ECS) for a user
        Returns: set of categories the user typically uses
        """
        if user_id in self.user_ecs_cache:
            return self.user_ecs_cache[user_id]
        
        try:
            if not user_history or len(user_history) == 0:
                return set()  # Empty ECS for new users
            
            # Extract categories from user history
            if isinstance(user_history, list):
                categories = [t.get('Category', 'Unknown') for t in user_history]
            else:
                categories = user_history['Category'].tolist()
            
            # Build ECS: categories that appear in at least 5% of transactions
            category_counts = {}
            for cat in categories:
                category_counts[cat] = category_counts.get(cat, 0) + 1
            
            total_transactions = len(categories)
            min_threshold = max(1, total_transactions * 0.05)  # At least 5% or 1 transaction
            
            ecs = {cat for cat, count in category_counts.items() if count >= min_threshold}
            
            # Cache the result
            self.user_ecs_cache[user_id] = ecs
            
            if VERBOSE:
                print(f"👤 User {user_id} ECS: {ecs}")
            
            return ecs
            
        except Exception as e:
            print(f"⚠ Error building ECS for user {user_id}: {e}")
            return set()
    
    def _apply_ecs_penalty(self, transaction, user_ecs):
        """Apply ECS behavioral penalty if category not in user's expected set"""
        category = transaction.get('Category', 'Unknown')
        
        if category not in user_ecs and len(user_ecs) > 0:
            if VERBOSE:
                print(f"⚠ ECS Penalty Applied: '{category}' not in user's expected categories")
            return ECS_PENALTY
        
        return 0.0
    
    def evaluate_transaction(self, transaction, user_id, user_history=None):
        """
        Main evaluation function for a single transaction
        Returns: (decision, final_score, explanation)
        """
        if user_history is None:
            user_history = []
        
        print(f"\n🔍 Evaluating transaction for user {user_id}:")
        print(f"   Amount: ${transaction.get('Amount', 0):,.2f}")
        print(f"   Category: {transaction.get('Category', 'Unknown')}")
        
        # Step 1: Get inherent anomaly score
        inherent_score = self._get_inherent_score(transaction)
        
        # Step 2: Build user ECS and apply behavioral penalty
        user_ecs = self._build_user_ecs(user_id, user_history)
        ecs_penalty = self._apply_ecs_penalty(transaction, user_ecs)
        
        # Step 3: Calculate preliminary score
        preliminary_score = min(1.0, inherent_score + ecs_penalty)
        
        explanation_parts = [
            f"Inherent score: {inherent_score:.2f}",
            f"ECS penalty: {ecs_penalty:.2f}" if ecs_penalty > 0 else "No ECS penalty",
            f"Preliminary: {preliminary_score:.2f}"
        ]
        
        # Step 4: Apply thresholds and determine action
        if preliminary_score <= LOW_RISK_THRESHOLD:
            decision = RISK_APPROVED
            final_score = preliminary_score
            explanation_parts.append("✅ Below low risk threshold")
            
        elif preliminary_score <= MEDIUM_RISK_THRESHOLD:
            # Escalate to Quantum Deep Scan
            explanation_parts.append("⚠ Medium risk - escalating to QDS")
            
            if QUANTUM_AVAILABLE:
                try:
                    quantum_score = get_quantum_deep_scan_score(transaction, user_history)
                    explanation_parts.append(f"Quantum scan: {quantum_score:.2f}")
                    
                    # Re-evaluate with quantum score
                    final_score = max(preliminary_score, quantum_score)
                    
                    if final_score <= MEDIUM_RISK_THRESHOLD:
                        decision = RISK_APPROVED
                        explanation_parts.append("✅ Quantum scan: approved")
                    else:
                        decision = RISK_FLAGGED
                        explanation_parts.append("🚨 Quantum scan: flagged")
                        
                except Exception as e:
                    print(f"⚠ Quantum scan failed: {e}")
                    decision = RISK_ESCALATED
                    final_score = preliminary_score
                    explanation_parts.append("⚠ Quantum scan failed - escalated")
            else:
                decision = RISK_ESCALATED
                final_score = preliminary_score
                explanation_parts.append("⚠ Quantum not available - escalated")
                
        else:
            decision = RISK_FLAGGED
            final_score = preliminary_score
            explanation_parts.append("🚨 Above high risk threshold")
        
        explanation = " | ".join(explanation_parts)
        
        # Log the decision
        self._log_decision(transaction, user_id, decision, final_score, explanation)
        
        return decision, final_score, explanation
    
    def _log_decision(self, transaction, user_id, decision, score, explanation):
        """Log decision for audit trail"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'amount': transaction.get('Amount', 0),
            'category': transaction.get('Category', 'Unknown'),
            'decision': decision,
            'score': score,
            'explanation': explanation
        }
        
        self.decision_log.append(log_entry)
        
        if LOG_DECISIONS:
            print(f"📋 Decision: {decision} (Score: {score:.3f})")
            print(f"   Reason: {explanation}")
    
    def run_simulation(self, transactions_file='transactions_scored.csv', num_transactions=10):
        """
        Run live monitoring simulation
        """
        print(f"\n🎬 Starting Q-Secure Live Simulation ({num_transactions} transactions)")
        print("=" * 60)
        
        try:
            # Load transaction data
            df = pd.read_csv(transactions_file)
            
            # Simulate different users and their histories
            user_scenarios = self._create_user_scenarios(df)
            
            # Process transactions
            decisions_summary = {'approved': 0, 'escalated': 0, 'flagged': 0}
            
            for i, (user_id, transaction, history) in enumerate(user_scenarios[:num_transactions]):
                print(f"\n📦 Transaction {i+1}/{num_transactions}")
                
                decision, score, explanation = self.evaluate_transaction(
                    transaction, user_id, history
                )
                
                # Update summary
                if 'APPROVED' in decision:
                    decisions_summary['approved'] += 1
                elif 'ESCALATED' in decision:
                    decisions_summary['escalated'] += 1
                elif 'FLAGGED' in decision:
                    decisions_summary['flagged'] += 1
            
            # Print summary
            self._print_simulation_summary(decisions_summary, num_transactions)
            
        except Exception as e:
            print(f"⚠ Error in simulation: {e}")
    
    def _create_user_scenarios(self, df):
        """Create realistic user scenarios with histories"""
        scenarios = []
        
        # Create 5 different user types
        user_types = {
            'user_regular': df[df['Category'].isin(['Food & Dining', 'Household & Utilities'])].sample(20, replace=True),
            'user_business': df[df['Category'].isin(['Business & Professional', 'Travel'])].sample(15, replace=True),
            'user_shopper': df[df['Category'].isin(['Personal Spending'])].sample(18, replace=True),
            'user_donor': df[df['Category'].isin(['Charity & Donations'])].sample(10, replace=True),
            'user_mixed': df.sample(25, replace=True)
        }
        
        for user_id, user_data in user_types.items():
            transactions = user_data.to_dict('records')
            
            # For each user, create scenarios where last transaction is "new"
            for i in range(min(5, len(transactions))):  # Up to 5 scenarios per user
                history = transactions[:max(1, len(transactions)-1)]  # All but last as history
                new_transaction = transactions[-1] if i == 0 else transactions[i]  # Vary new transaction
                
                scenarios.append((user_id, new_transaction, history))
        
        return scenarios
    
    def _print_simulation_summary(self, summary, total):
        """Print simulation results summary"""
        print("\n" + "=" * 60)
        print("🎯 Q-SECURE SIMULATION RESULTS")
        print("=" * 60)
        print(f"Total Transactions Processed: {total}")
        print(f"✅ Approved: {summary['approved']} ({summary['approved']/total*100:.1f}%)")
        print(f"⚠ Escalated to QDS: {summary['escalated']} ({summary['escalated']/total*100:.1f}%)")
        print(f"🚨 Flagged: {summary['flagged']} ({summary['flagged']/total*100:.1f}%)")
        print("\n📊 Performance Metrics:")
        print(f"   Low Risk Rate: {summary['approved']/total*100:.1f}%")
        print(f"   Medium Risk Rate: {summary['escalated']/total*100:.1f}%")
        print(f"   High Risk Rate: {summary['flagged']/total*100:.1f}%")
        
        if len(self.decision_log) > 0:
            avg_score = np.mean([entry['score'] for entry in self.decision_log])
            print(f"   Average Risk Score: {avg_score:.3f}")
        
        print("=" * 60)
    
    def export_decision_log(self, filename='q_secure_decisions.json'):
        """Export decision log for analysis"""
        try:
            with open(filename, 'w') as f:
                json.dump(self.decision_log, f, indent=2)
            print(f"📄 Decision log exported to {filename}")
        except Exception as e:
            print(f"⚠ Error exporting log: {e}")

def main():
    """Main function to run Q-Secure simulation"""
    print("🔐 Q-SECURE FRAUD DETECTION SYSTEM")
    print("Combining Classical ML + Behavioral Analysis + Quantum Deep Scan")
    print("=" * 60)
    
    # Initialize Q-Secure system
    q_secure = QSecureFraudDetector()
    
    # Run simulation
    q_secure.run_simulation(num_transactions=15)
    
    # Export logs
    q_secure.export_decision_log()
    
    print("\n✅ Q-Secure simulation completed!")
    print("💡 Ready for hackathon demo!")

if __name__ == "__main__":
    main()
