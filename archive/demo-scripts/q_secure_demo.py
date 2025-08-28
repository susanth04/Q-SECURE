# Q-Secure Demo - Minimal Version for Hackathon
# This version works even without all dependencies installed

import json
from datetime import datetime

# Q-Secure Configuration (Minimal)
LOW_RISK_THRESHOLD = 0.30
MEDIUM_RISK_THRESHOLD = 0.70
ECS_PENALTY = 0.40

class QSecureDemo:
    def __init__(self):
        self.score_map = self._create_score_map()
        self.decision_log = []
        print("🔐 Q-SECURE FRAUD DETECTION DEMO")
        print("🚀 System Initialized")
    
    def _create_score_map(self):
        """Built-in score mapping for demo"""
        return {
            'Charity & Donations': 0.9,
            'Travel': 0.8,
            'P2P (Peer-to-Peer)': 0.75,
            'Business & Professional': 0.55,
            'Personal Spending': 0.2,
            'Food & Dining': 0.1,
            'Household & Utilities': 0.05,
            'Government & Civic': 0.25,
            'Subscriptions & Entertainment': 0.1,
            'Unknown': 0.5
        }
    
    def build_ecs(self, user_history):
        """Build Expected Category Set from user history"""
        if not user_history:
            return set()
        
        categories = [t['category'] for t in user_history]
        category_counts = {}
        for cat in categories:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        total = len(categories)
        threshold = max(1, total * 0.05)  # 5% threshold
        
        return {cat for cat, count in category_counts.items() if count >= threshold}
    
    def quantum_deep_scan_simulation(self, transaction, user_history):
        """Simulate Quantum Deep Scan (demo version)"""
        print("🔬 Initiating Quantum Deep Scan...")
        
        # Simulate quantum processing
        amount = transaction['amount']
        category = transaction['category']
        
        # Behavioral deviation scoring
        user_categories = [t['category'] for t in user_history] if user_history else []
        category_frequency = user_categories.count(category) / max(1, len(user_categories))
        
        # Amount-based quantum scoring
        normalized_amount = min(1.0, amount / 100000)  # Normalize to 100k
        
        # Simulate quantum entanglement effects
        if category_frequency == 0:  # Never seen category
            behavioral_score = 0.9
        elif category_frequency < 0.1:
            behavioral_score = 0.7
        else:
            behavioral_score = 0.2
        
        # Quantum score combination
        quantum_score = 0.6 * behavioral_score + 0.4 * normalized_amount
        
        print(f"🔬 Quantum Deep Scan Result: {quantum_score:.3f}")
        return quantum_score
    
    def evaluate_transaction(self, transaction, user_id, user_history=None):
        """Main evaluation logic"""
        if user_history is None:
            user_history = []
        
        print(f"\n🔍 Evaluating Transaction for User {user_id}")
        print(f"   💰 Amount: ${transaction['amount']:,.2f}")
        print(f"   📂 Category: {transaction['category']}")
        
        # Step 1: Inherent score
        inherent_score = self.score_map.get(transaction['category'], 0.5)
        print(f"   📊 Inherent Score: {inherent_score:.2f}")
        
        # Step 2: ECS Analysis
        user_ecs = self.build_ecs(user_history)
        ecs_penalty = ECS_PENALTY if transaction['category'] not in user_ecs and len(user_ecs) > 0 else 0
        
        if ecs_penalty > 0:
            print(f"   ⚠ ECS Penalty: +{ecs_penalty:.2f} (category not in user's expected set)")
            print(f"     User's ECS: {user_ecs}")
        else:
            print(f"   ✅ No ECS Penalty (category in expected set or new user)")
        
        # Step 3: Preliminary score
        preliminary_score = min(1.0, inherent_score + ecs_penalty)
        print(f"   🎯 Preliminary Score: {preliminary_score:.2f}")
        
        # Step 4: Apply thresholds
        if preliminary_score <= LOW_RISK_THRESHOLD:
            decision = "✅ APPROVED"
            final_score = preliminary_score
            reason = f"Low risk (≤{LOW_RISK_THRESHOLD})"
            
        elif preliminary_score <= MEDIUM_RISK_THRESHOLD:
            print(f"   ⚠ Medium Risk - Escalating to Quantum Deep Scan")
            quantum_score = self.quantum_deep_scan_simulation(transaction, user_history)
            final_score = max(preliminary_score, quantum_score)
            
            if final_score <= MEDIUM_RISK_THRESHOLD:
                decision = "✅ APPROVED"
                reason = f"Quantum scan approved (final: {final_score:.2f})"
            else:
                decision = "🚨 FLAGGED"
                reason = f"Quantum scan flagged (final: {final_score:.2f})"
                
        else:
            decision = "🚨 FLAGGED"
            final_score = preliminary_score
            reason = f"High risk (>{MEDIUM_RISK_THRESHOLD})"
        
        # Log decision
        self.decision_log.append({
            'user_id': user_id,
            'amount': transaction['amount'],
            'category': transaction['category'],
            'decision': decision,
            'final_score': final_score,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        })
        
        print(f"   🎯 FINAL DECISION: {decision}")
        print(f"   📈 Final Score: {final_score:.3f}")
        print(f"   💡 Reason: {reason}")
        
        return decision, final_score, reason
    
    def run_demo_scenarios(self):
        """Run predefined demo scenarios"""
        print("\n" + "="*60)
        print("🎬 Q-SECURE LIVE DEMO - FRAUD DETECTION SCENARIOS")
        print("="*60)
        
        scenarios = [
            {
                'user_id': 'user_001',
                'transaction': {'amount': 500, 'category': 'Food & Dining'},
                'history': [
                    {'amount': 45, 'category': 'Food & Dining'},
                    {'amount': 120, 'category': 'Household & Utilities'},
                    {'amount': 80, 'category': 'Food & Dining'}
                ],
                'description': 'Regular user, normal transaction'
            },
            {
                'user_id': 'user_002', 
                'transaction': {'amount': 25000, 'category': 'Charity & Donations'},
                'history': [
                    {'amount': 200, 'category': 'Personal Spending'},
                    {'amount': 150, 'category': 'Food & Dining'},
                    {'amount': 300, 'category': 'Personal Spending'}
                ],
                'description': 'Unusual large donation - not in user ECS'
            },
            {
                'user_id': 'user_003',
                'transaction': {'amount': 15000, 'category': 'Personal Spending'},
                'history': [
                    {'amount': 12000, 'category': 'Personal Spending'},
                    {'amount': 8000, 'category': 'Personal Spending'},
                    {'amount': 5000, 'category': 'Personal Spending'}
                ],
                'description': 'High spender, category in ECS'
            },
            {
                'user_id': 'user_004',
                'transaction': {'amount': 75000, 'category': 'P2P (Peer-to-Peer)'},
                'history': [],
                'description': 'New user, large P2P transfer'
            },
            {
                'user_id': 'user_005',
                'transaction': {'amount': 2000, 'category': 'Travel'},
                'history': [
                    {'amount': 1500, 'category': 'Travel'},
                    {'amount': 800, 'category': 'Food & Dining'},
                    {'amount': 2200, 'category': 'Travel'}
                ],
                'description': 'Travel user, normal transaction'
            }
        ]
        
        summary = {'approved': 0, 'flagged': 0}
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n📦 SCENARIO {i}: {scenario['description']}")
            print("-" * 40)
            
            decision, score, reason = self.evaluate_transaction(
                scenario['transaction'],
                scenario['user_id'],
                scenario['history']
            )
            
            if 'APPROVED' in decision:
                summary['approved'] += 1
            else:
                summary['flagged'] += 1
        
        # Print summary
        print("\n" + "="*60)
        print("📊 DEMO RESULTS SUMMARY")
        print("="*60)
        print(f"Total Scenarios: {len(scenarios)}")
        print(f"✅ Approved: {summary['approved']} ({summary['approved']/len(scenarios)*100:.1f}%)")
        print(f"🚨 Flagged: {summary['flagged']} ({summary['flagged']/len(scenarios)*100:.1f}%)")
        
        avg_score = sum(entry['final_score'] for entry in self.decision_log) / len(self.decision_log)
        print(f"📈 Average Risk Score: {avg_score:.3f}")
        print("="*60)
        
        return self.decision_log

def main():
    """Run Q-Secure demo"""
    demo = QSecureDemo()
    results = demo.run_demo_scenarios()
    
    # Save results
    with open('q_secure_demo_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n🎉 Q-SECURE DEMO COMPLETED!")
    print("💾 Results saved to 'q_secure_demo_results.json'")
    print("🚀 Ready for hackathon presentation!")

if __name__ == "__main__":
    main()
