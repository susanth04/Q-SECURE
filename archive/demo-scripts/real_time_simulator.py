# Real-Time Transaction Simulator for Q-Secure Demo
import asyncio
import json
import random
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any
import threading
import queue

class RealTimeTransactionSimulator:
    """Simulates real-time transactions for live demo"""
    
    def __init__(self):
        self.users = self._generate_mock_users()
        self.transaction_queue = queue.Queue()
        self.is_running = False
        self.transaction_history = {}
        
    def _generate_mock_users(self) -> Dict[str, Dict]:
        """Generate realistic mock users with spending patterns"""
        return {
            "alice_2024": {
                "name": "Alice Johnson",
                "spending_pattern": ["Food & Dining", "Household & Utilities", "Personal Spending"],
                "avg_amount": 150,
                "risk_profile": "low"
            },
            "bob_crypto": {
                "name": "Bob Wilson", 
                "spending_pattern": ["Investment", "Business & Professional", "Travel"],
                "avg_amount": 800,
                "risk_profile": "medium"
            },
            "charlie_new": {
                "name": "Charlie Brown",
                "spending_pattern": ["Food & Dining", "Subscriptions & Entertainment"],
                "avg_amount": 75,
                "risk_profile": "low"
            },
            "diana_donor": {
                "name": "Diana Prince",
                "spending_pattern": ["Charity & Donations", "Government & Civic", "P2P (Peer-to-Peer)"],
                "avg_amount": 500,
                "risk_profile": "high"
            },
            "eve_suspicious": {
                "name": "Eve Shadow",
                "spending_pattern": ["P2P (Peer-to-Peer)", "Charity & Donations"],
                "avg_amount": 1200,
                "risk_profile": "very_high"
            }
        }
    
    def generate_transaction(self) -> Dict[str, Any]:
        """Generate a realistic transaction"""
        user_id = random.choice(list(self.users.keys()))
        user = self.users[user_id]
        
        # Generate amount based on user profile
        base_amount = user["avg_amount"]
        if user["risk_profile"] == "very_high":
            amount = random.uniform(base_amount * 0.5, base_amount * 3)
        elif user["risk_profile"] == "high":
            amount = random.uniform(base_amount * 0.7, base_amount * 2)
        else:
            amount = random.uniform(base_amount * 0.3, base_amount * 1.5)
        
        # Choose category - sometimes unusual for demo
        if random.random() < 0.15:  # 15% chance of unusual category
            all_categories = [
                "Food & Dining", "Personal Spending", "Household & Utilities",
                "Travel", "Business & Professional", "Charity & Donations",
                "P2P (Peer-to-Peer)", "Government & Civic", "Investment",
                "Subscriptions & Entertainment"
            ]
            category = random.choice([cat for cat in all_categories 
                                    if cat not in user["spending_pattern"]])
        else:
            category = random.choice(user["spending_pattern"])
        
        # Generate recipient for P2P
        recipient = None
        if category == "P2P (Peer-to-Peer)":
            recipients = [uid for uid in self.users.keys() if uid != user_id]
            recipient = random.choice(recipients)
        
        transaction = {
            "id": f"txn_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            "timestamp": datetime.now().isoformat(),
            "sender_id": user_id,
            "sender_name": user["name"],
            "recipient_id": recipient,
            "recipient_name": self.users[recipient]["name"] if recipient else None,
            "amount": round(amount, 2),
            "category": category,
            "description": self._generate_description(category, amount),
            "status": "pending",
            "risk_score": None,
            "decision": None,
            "model_used": None,
            "processing_time_ms": None
        }
        
        return transaction
    
    def _generate_description(self, category: str, amount: float) -> str:
        """Generate realistic transaction descriptions"""
        descriptions = {
            "Food & Dining": [
                f"Payment to Restaurant - ${amount:.2f}",
                f"Grocery Store Purchase - ${amount:.2f}",
                f"Food Delivery Order - ${amount:.2f}",
                f"Coffee Shop Payment - ${amount:.2f}"
            ],
            "Personal Spending": [
                f"Online Shopping - ${amount:.2f}",
                f"Retail Purchase - ${amount:.2f}",
                f"Personal Care - ${amount:.2f}",
                f"Clothing Store - ${amount:.2f}"
            ],
            "Travel": [
                f"Flight Booking - ${amount:.2f}",
                f"Hotel Reservation - ${amount:.2f}",
                f"Car Rental - ${amount:.2f}",
                f"Travel Insurance - ${amount:.2f}"
            ],
            "P2P (Peer-to-Peer)": [
                f"Money Transfer - ${amount:.2f}",
                f"Split Bill Payment - ${amount:.2f}",
                f"Loan Repayment - ${amount:.2f}",
                f"Gift Transfer - ${amount:.2f}"
            ],
            "Charity & Donations": [
                f"Charitable Donation - ${amount:.2f}",
                f"NGO Contribution - ${amount:.2f}",
                f"Disaster Relief Fund - ${amount:.2f}",
                f"Educational Support - ${amount:.2f}"
            ]
        }
        
        category_descriptions = descriptions.get(category, [f"{category} - ${amount:.2f}"])
        return random.choice(category_descriptions)
    
    def get_user_history(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get recent transaction history for a user"""
        if user_id not in self.transaction_history:
            # Generate some initial history
            self.transaction_history[user_id] = []
            user = self.users[user_id]
            
            # Generate 5-15 historical transactions
            for _ in range(random.randint(5, 15)):
                hist_date = datetime.now() - timedelta(days=random.randint(1, 90))
                category = random.choice(user["spending_pattern"])
                amount = random.uniform(user["avg_amount"] * 0.5, user["avg_amount"] * 1.2)
                
                self.transaction_history[user_id].append({
                    "amount": round(amount, 2),
                    "category": category,
                    "date": hist_date.isoformat()
                })
        
        return self.transaction_history[user_id][-limit:]
    
    def start_simulation(self, interval: float = 3.0):
        """Start generating transactions at regular intervals"""
        self.is_running = True
        
        def generate_loop():
            while self.is_running:
                transaction = self.generate_transaction()
                self.transaction_queue.put(transaction)
                print(f"🔄 Generated transaction: {transaction['sender_name']} → ${transaction['amount']:.2f} ({transaction['category']})")
                time.sleep(interval + random.uniform(-1, 1))  # Add some randomness
        
        # Start in background thread
        thread = threading.Thread(target=generate_loop, daemon=True)
        thread.start()
        print(f"🚀 Real-time transaction simulation started (interval: {interval}s)")
    
    def stop_simulation(self):
        """Stop the transaction simulation"""
        self.is_running = False
        print("⏹️  Real-time simulation stopped")
    
    def get_next_transaction(self) -> Dict[str, Any] | None:
        """Get the next transaction from the queue"""
        try:
            return self.transaction_queue.get_nowait()
        except queue.Empty:
            return None
    
    def get_live_stats(self) -> Dict[str, Any]:
        """Get live statistics for dashboard"""
        return {
            "active_users": len(self.users),
            "pending_transactions": self.transaction_queue.qsize(),
            "simulation_running": self.is_running,
            "timestamp": datetime.now().isoformat()
        }

# Demo Real-Time Analysis
if __name__ == "__main__":
    print("🎭 Q-SECURE REAL-TIME TRANSACTION SIMULATOR")
    print("=" * 50)
    
    simulator = RealTimeTransactionSimulator()
    
    # Show available users
    print("\n👥 MOCK USERS:")
    for user_id, user_data in simulator.users.items():
        print(f"  {user_id}: {user_data['name']} (Risk: {user_data['risk_profile']})")
    
    print("\n🔄 Starting simulation... (Press Ctrl+C to stop)")
    
    try:
        # Start simulation
        simulator.start_simulation(interval=2.0)
        
        # Process transactions in real-time
        while True:
            transaction = simulator.get_next_transaction()
            if transaction:
                print(f"\n💰 NEW TRANSACTION:")
                print(f"   From: {transaction['sender_name']} ({transaction['sender_id']})")
                if transaction['recipient_name']:
                    print(f"   To: {transaction['recipient_name']} ({transaction['recipient_id']})")
                print(f"   Amount: ${transaction['amount']:.2f}")
                print(f"   Category: {transaction['category']}")
                print(f"   Description: {transaction['description']}")
                print(f"   Status: {transaction['status']}")
                
                # Get user history
                history = simulator.get_user_history(transaction['sender_id'])
                print(f"   History: {len(history)} previous transactions")
                
                # Simulate analysis delay
                print("   🔍 Analyzing with Q-Secure...")
                time.sleep(0.5)
                
                # Mock fraud analysis result
                if transaction['category'] not in simulator.users[transaction['sender_id']]['spending_pattern']:
                    risk_score = random.uniform(0.4, 0.8)
                    decision = "QUANTUM_SCAN" if risk_score > 0.3 else "APPROVED"
                elif transaction['amount'] > simulator.users[transaction['sender_id']]['avg_amount'] * 2:
                    risk_score = random.uniform(0.6, 0.9)
                    decision = "FLAGGED"
                else:
                    risk_score = random.uniform(0.1, 0.4)
                    decision = "APPROVED"
                
                print(f"   📊 Risk Score: {risk_score:.3f}")
                print(f"   ✅ Decision: {decision}")
                
            time.sleep(1)
            
    except KeyboardInterrupt:
        simulator.stop_simulation()
        print("\n👋 Simulation stopped. Goodbye!")
