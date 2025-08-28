# Transaction Storage and Management System
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
import uuid
import logging

logger = logging.getLogger(__name__)

@dataclass
class Transaction:
    id: str
    user_id: str
    amount: float
    category: str
    date: str
    risk_score: float
    decision: str
    reasoning: str
    model_used: str
    processing_time_ms: float
    recipient_id: str = None
    recipient_name: str = None
    quantum_analysis: Optional[Dict[str, Any]] = None
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class User:
    id: str
    name: str
    email: str
    balance: float
    risk_profile: str
    created_at: str
    last_transaction: Optional[str] = None
    total_transactions: int = 0
    
    def __post_init__(self):
        if not hasattr(self, 'created_at') or self.created_at is None:
            self.created_at = datetime.now().isoformat()

class TransactionStorage:
    """Simple file-based storage for transactions and users"""
    
    def __init__(self, data_dir: str = "data/storage"):
        self.data_dir = data_dir
        self.transactions_file = os.path.join(data_dir, "transactions.json")
        self.users_file = os.path.join(data_dir, "users.json")
        self.admin_file = os.path.join(data_dir, "admins.json")
        
        # Create data directory if it doesn't exist
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize files if they don't exist
        self._initialize_storage()
        
    def _initialize_storage(self):
        """Initialize storage files with default data"""
        
        # Initialize transactions file
        if not os.path.exists(self.transactions_file):
            with open(self.transactions_file, 'w') as f:
                json.dump([], f)
        
        # Initialize users file with sample users
        if not os.path.exists(self.users_file):
            sample_users = [
                User(
                    id="alice_johnson",
                    name="Alice Johnson", 
                    email="alice@example.com",
                    balance=5000.0,
                    risk_profile="low",
                    created_at=datetime.now().isoformat()
                ),
                User(
                    id="bob_smith",
                    name="Bob Smith",
                    email="bob@example.com", 
                    balance=3000.0,
                    risk_profile="medium",
                    created_at=datetime.now().isoformat()
                ),
                User(
                    id="charlie_brown",
                    name="Charlie Brown",
                    email="charlie@example.com",
                    balance=1500.0,
                    risk_profile="high",
                    created_at=datetime.now().isoformat()
                )
            ]
            with open(self.users_file, 'w') as f:
                json.dump([asdict(user) for user in sample_users], f, indent=2)
        
        # Initialize admin file
        if not os.path.exists(self.admin_file):
            default_admins = [
                {
                    "id": "admin_001",
                    "username": "admin",
                    "password": "admin123",  # In production, use hashed passwords
                    "name": "System Administrator",
                    "email": "admin@qsecure.com",
                    "role": "super_admin",
                    "created_at": datetime.now().isoformat()
                },
                {
                    "id": "admin_002", 
                    "username": "analyst",
                    "password": "analyst123",
                    "name": "Risk Analyst",
                    "email": "analyst@qsecure.com",
                    "role": "analyst",
                    "created_at": datetime.now().isoformat()
                }
            ]
            
            with open(self.admin_file, 'w') as f:
                json.dump(default_admins, f, indent=2)
    
    def save_transaction(self, transaction: Transaction) -> bool:
        """Save a transaction to storage"""
        try:
            # Load existing transactions
            transactions = self.get_all_transactions()
            
            # Add new transaction
            transactions.append(asdict(transaction))
            
            # Save back to file
            with open(self.transactions_file, 'w') as f:
                json.dump(transactions, f, indent=2)
            
            # Update user's transaction count
            self._update_user_transaction_count(transaction.user_id)
            
            logger.info(f"Transaction saved: {transaction.id}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving transaction: {e}")
            return False
    
    def get_user_transactions(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get transactions for a specific user"""
        try:
            transactions = self.get_all_transactions()
            user_transactions = [t for t in transactions if t.get('user_id') == user_id]
            
            # Sort by date (newest first)
            user_transactions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
            return user_transactions[:limit]
            
        except Exception as e:
            logger.error(f"Error getting user transactions: {e}")
            return []
    
    def get_all_transactions(self, limit: int = None) -> List[Dict[str, Any]]:
        """Get all transactions"""
        try:
            with open(self.transactions_file, 'r') as f:
                transactions = json.load(f)
            
            # Sort by date (newest first)
            transactions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
            if limit:
                return transactions[:limit]
            return transactions
            
        except Exception as e:
            logger.error(f"Error getting transactions: {e}")
            return []
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        try:
            with open(self.users_file, 'r') as f:
                users = json.load(f)

            for user in users:
                if user.get('id') == user_id:
                    return user
            return None

        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None

    def create_user_if_not_exists(self, user_id: str, name: str = None, email: str = None) -> Dict[str, Any]:
        """Create a user if they don't exist"""
        try:
            # Check if user already exists
            existing_user = self.get_user(user_id)
            if existing_user:
                return existing_user

            # Create new user
            new_user = {
                'id': user_id,
                'name': name or f"User {user_id[:8]}",
                'email': email or f"{user_id[:8]}@example.com",
                'balance': 10000.0,  # Starting balance
                'risk_profile': 'low',
                'created_at': datetime.now().isoformat(),
                'total_transactions': 0,
                'last_transaction': None
            }

            # Load existing users
            with open(self.users_file, 'r') as f:
                users = json.load(f)

            # Add new user
            users.append(new_user)

            # Save back to file
            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=2)

            logger.info(f"Created new user: {user_id} with balance: {new_user['balance']}")
            return new_user

        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None
    
    def get_all_users(self) -> List[Dict[str, Any]]:
        """Get all users"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return []
    
    def authenticate_admin(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate admin user"""
        try:
            with open(self.admin_file, 'r') as f:
                admins = json.load(f)
            
            for admin in admins:
                if admin.get('username') == username and admin.get('password') == password:
                    # Remove password from returned data
                    admin_data = admin.copy()
                    del admin_data['password']
                    return admin_data
            return None
            
        except Exception as e:
            logger.error(f"Error authenticating admin: {e}")
            return None
    
    def get_transaction_stats(self) -> Dict[str, Any]:
        """Get transaction statistics for admin dashboard"""
        try:
            transactions = self.get_all_transactions()
            
            if not transactions:
                return {
                    "total_transactions": 0,
                    "total_amount": 0,
                    "approved_count": 0,
                    "flagged_count": 0,
                    "escalated_count": 0,
                    "avg_risk_score": 0,
                    "recent_transactions": []
                }
            
            total_amount = sum(t.get('amount', 0) for t in transactions)
            approved_count = len([t for t in transactions if 'APPROVED' in t.get('decision', '')])
            flagged_count = len([t for t in transactions if 'FLAGGED' in t.get('decision', '')])
            escalated_count = len([t for t in transactions if 'ESCALATED' in t.get('decision', '')])
            
            risk_scores = [t.get('risk_score', 0) for t in transactions if t.get('risk_score')]
            avg_risk_score = sum(risk_scores) / len(risk_scores) if risk_scores else 0
            
            return {
                "total_transactions": len(transactions),
                "total_amount": total_amount,
                "approved_count": approved_count,
                "flagged_count": flagged_count,
                "escalated_count": escalated_count,
                "avg_risk_score": avg_risk_score,
                "recent_transactions": transactions[:10]  # Last 10 transactions
            }
            
        except Exception as e:
            logger.error(f"Error getting transaction stats: {e}")
            return {}
    
    def _update_user_transaction_count(self, user_id: str):
        """Update user's transaction count"""
        try:
            with open(self.users_file, 'r') as f:
                users = json.load(f)

            for user in users:
                if user.get('id') == user_id:
                    user['total_transactions'] = user.get('total_transactions', 0) + 1
                    user['last_transaction'] = datetime.now().isoformat()
                    break

            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=2)

        except Exception as e:
            logger.error(f"Error updating user transaction count: {e}")

    def update_user_balance(self, user_id: str, amount: float, transaction_type: str = "debit"):
        """Update user balance after a transaction"""
        try:
            with open(self.users_file, 'r') as f:
                users = json.load(f)

            for user in users:
                if user['id'] == user_id:
                    current_balance = user.get('balance', 0.0)
                    if transaction_type == "debit":
                        user['balance'] = current_balance - amount
                    else:  # credit
                        user['balance'] = current_balance + amount

                    logger.info(f"Updated balance for {user_id}: {current_balance} -> {user['balance']}")
                    break

            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=2)

        except Exception as e:
            logger.error(f"Error updating user balance: {e}")

# Global storage instance
storage = TransactionStorage()
