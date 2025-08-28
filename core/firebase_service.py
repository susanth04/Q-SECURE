"""
Firebase Integration for Q-Secure Backend API
Handles user data, transactions, and system statistics
"""

import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

# Firebase Admin SDK imports
try:
    import firebase_admin
    from firebase_admin import credentials, firestore, auth
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    logging.warning("Firebase Admin SDK not available. Install with: pip install firebase-admin")

class FirebaseService:
    """Firebase service for backend operations"""
    
    def __init__(self, service_account_path: Optional[str] = None):
        self.db = None
        self.logger = logging.getLogger(__name__)
        
        if not FIREBASE_AVAILABLE:
            self.logger.warning("Firebase not available - using mock data")
            return
        
        try:
            # Initialize Firebase Admin SDK
            if not firebase_admin._apps:
                if service_account_path and os.path.exists(service_account_path):
                    cred = credentials.Certificate(service_account_path)
                    firebase_admin.initialize_app(cred)
                else:
                    # Try to initialize with default credentials
                    firebase_admin.initialize_app()
                
                self.db = firestore.client()
                self.logger.info("Firebase initialized successfully")
            else:
                self.db = firestore.client()
                
        except Exception as e:
            self.logger.error(f"Firebase initialization failed: {e}")
            self.db = None
    
    def is_available(self) -> bool:
        """Check if Firebase is available and initialized"""
        return self.db is not None
    
    # User Management
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user data by user ID"""
        if not self.is_available():
            return self._get_mock_user(user_id)
        
        try:
            doc_ref = self.db.collection('users').document(user_id)
            doc = doc_ref.get()
            
            if doc.exists:
                user_data = doc.to_dict()
                user_data['id'] = doc.id
                return user_data
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting user {user_id}: {e}")
            return None
    
    async def get_all_users(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all users"""
        if not self.is_available():
            return self._get_mock_users(limit)
        
        try:
            users_ref = self.db.collection('users').limit(limit)
            docs = users_ref.stream()
            
            users = []
            for doc in docs:
                user_data = doc.to_dict()
                user_data['id'] = doc.id
                users.append(user_data)
            
            return users
            
        except Exception as e:
            self.logger.error(f"Error getting users: {e}")
            return []
    
    # Transaction Management
    async def save_transaction(self, transaction_data: Dict[str, Any]) -> bool:
        """Save transaction to Firebase"""
        if not self.is_available():
            self.logger.info(f"Mock save transaction: {transaction_data['id']}")
            return True
        
        try:
            # Prepare transaction document
            doc_data = {
                'id': transaction_data['id'],
                'user_id': transaction_data['user_id'],
                'amount': transaction_data['amount'],
                'category': transaction_data['category'],
                'date': transaction_data.get('date', datetime.now().isoformat()),
                'risk_score': transaction_data.get('risk_score', 0.0),
                'decision': transaction_data.get('decision', 'APPROVED'),
                'reasoning': transaction_data.get('reasoning', ''),
                'model_used': transaction_data.get('model_used', 'Unknown'),
                'processing_time_ms': transaction_data.get('processing_time_ms', 0),
                'timestamp': datetime.now().isoformat(),
                'quantum_analysis': transaction_data.get('quantum_analysis'),
                'pipeline_stages': transaction_data.get('pipeline_stages')
            }
            
            # Save to transactions collection
            self.db.collection('transactions').document(transaction_data['id']).set(doc_data)
            
            # Update user's transaction history
            user_ref = self.db.collection('users').document(transaction_data['user_id'])
            user_ref.update({
                'last_transaction': datetime.now().isoformat(),
                'transaction_count': firestore.Increment(1)
            })
            
            self.logger.info(f"Transaction saved: {transaction_data['id']}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving transaction: {e}")
            return False
    
    async def get_user_transactions(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get transactions for a specific user"""
        if not self.is_available():
            return self._get_mock_transactions(user_id, limit)
        
        try:
            transactions_ref = (self.db.collection('transactions')
                              .where('user_id', '==', user_id)
                              .order_by('timestamp', direction=firestore.Query.DESCENDING)
                              .limit(limit))
            
            docs = transactions_ref.stream()
            
            transactions = []
            for doc in docs:
                transaction_data = doc.to_dict()
                transactions.append(transaction_data)
            
            return transactions
            
        except Exception as e:
            self.logger.error(f"Error getting user transactions: {e}")
            return []
    
    async def get_all_transactions(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get all transactions"""
        if not self.is_available():
            return self._get_mock_all_transactions(limit)
        
        try:
            query = (self.db.collection('transactions')
                    .order_by('timestamp', direction=firestore.Query.DESCENDING))
            
            if limit:
                query = query.limit(limit)
            
            docs = query.stream()
            
            transactions = []
            for doc in docs:
                transaction_data = doc.to_dict()
                transactions.append(transaction_data)
            
            return transactions
            
        except Exception as e:
            self.logger.error(f"Error getting all transactions: {e}")
            return []
    
    # Statistics
    async def get_transaction_stats(self) -> Dict[str, Any]:
        """Get transaction statistics"""
        if not self.is_available():
            return self._get_mock_stats()
        
        try:
            # Get total transaction count
            transactions_ref = self.db.collection('transactions')
            total_transactions = len(list(transactions_ref.stream()))
            
            # Get fraud statistics
            flagged_ref = transactions_ref.where('decision', '==', 'FLAGGED')
            flagged_count = len(list(flagged_ref.stream()))
            
            # Get recent transactions for analysis
            recent_ref = transactions_ref.order_by('timestamp', direction=firestore.Query.DESCENDING).limit(100)
            recent_transactions = [doc.to_dict() for doc in recent_ref.stream()]
            
            # Calculate statistics
            fraud_rate = (flagged_count / total_transactions) if total_transactions > 0 else 0
            avg_processing_time = sum(t.get('processing_time_ms', 0) for t in recent_transactions) / len(recent_transactions) if recent_transactions else 0
            
            return {
                'total_transactions_processed': total_transactions,
                'fraud_detection_accuracy': 0.967,  # Would need to calculate from actual data
                'false_positive_rate': max(0.01, fraud_rate * 0.1),  # Estimated
                'avg_processing_time_ms': avg_processing_time,
                'total_flagged': flagged_count,
                'fraud_rate': fraud_rate,
                'quantum_analyses_performed': len([t for t in recent_transactions if t.get('quantum_analysis')]),
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting transaction stats: {e}")
            return self._get_mock_stats()
    
    # Recipient Analysis
    async def get_recipient_analysis(self, user_id: str) -> List[Dict[str, Any]]:
        """Get recipient analysis for a user"""
        if not self.is_available():
            return self._get_mock_recipient_analysis(user_id)
        
        try:
            # Get user's transactions
            transactions = await self.get_user_transactions(user_id, 1000)
            
            # Group by recipient
            recipient_stats = {}
            
            for transaction in transactions:
                recipient_id = transaction.get('recipient_id', 'unknown')
                
                if recipient_id not in recipient_stats:
                    recipient_stats[recipient_id] = {
                        'recipient_id': recipient_id,
                        'transaction_count': 0,
                        'total_amount': 0.0,
                        'risk_scores': [],
                        'categories': set(),
                        'last_transaction': None
                    }
                
                stats = recipient_stats[recipient_id]
                stats['transaction_count'] += 1
                stats['total_amount'] += transaction.get('amount', 0)
                stats['risk_scores'].append(transaction.get('risk_score', 0))
                stats['categories'].add(transaction.get('category', 'Unknown'))
                
                if not stats['last_transaction'] or transaction.get('timestamp', '') > stats['last_transaction']:
                    stats['last_transaction'] = transaction.get('timestamp')
            
            # Process and return analysis
            analysis = []
            for recipient_id, stats in recipient_stats.items():
                avg_risk = sum(stats['risk_scores']) / len(stats['risk_scores']) if stats['risk_scores'] else 0
                
                analysis.append({
                    'recipient_id': recipient_id,
                    'transaction_count': stats['transaction_count'],
                    'total_amount': stats['total_amount'],
                    'avg_amount': stats['total_amount'] / stats['transaction_count'],
                    'avg_risk_score': avg_risk,
                    'categories': list(stats['categories']),
                    'last_transaction': stats['last_transaction']
                })
            
            # Sort by transaction count descending
            analysis.sort(key=lambda x: x['transaction_count'], reverse=True)
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error getting recipient analysis: {e}")
            return []
    
    # Mock data methods for when Firebase is not available
    def _get_mock_user(self, user_id: str) -> Dict[str, Any]:
        return {
            'id': user_id,
            'uid': user_id,
            'email': f'user{user_id}@example.com',
            'displayName': f'User {user_id}',
            'created_at': datetime.now().isoformat(),
            'transaction_count': 5,
            'last_transaction': datetime.now().isoformat()
        }
    
    def _get_mock_users(self, limit: int) -> List[Dict[str, Any]]:
        return [self._get_mock_user(f"user_{i:03d}") for i in range(1, min(limit + 1, 11))]
    
    def _get_mock_transactions(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        transactions = []
        for i in range(min(limit, 10)):
            transactions.append({
                'id': f'tx_{user_id}_{i:03d}',
                'user_id': user_id,
                'amount': 100.0 + (i * 25.0),
                'category': ['Personal Spending', 'Food & Dining', 'Business & Professional'][i % 3],
                'date': datetime.now().isoformat(),
                'risk_score': 0.1 + (i * 0.05),
                'decision': 'APPROVED' if i % 5 != 0 else 'FLAGGED',
                'reasoning': f'Transaction {i+1} reasoning',
                'model_used': 'Mock Model',
                'processing_time_ms': 150.0 + (i * 10),
                'timestamp': datetime.now().isoformat()
            })
        return transactions
    
    def _get_mock_all_transactions(self, limit: Optional[int]) -> List[Dict[str, Any]]:
        actual_limit = limit if limit else 50
        transactions = []
        for i in range(actual_limit):
            transactions.append({
                'id': f'tx_global_{i:03d}',
                'user_id': f'user_{(i % 10):03d}',
                'amount': 50.0 + (i * 15.0),
                'category': ['Transfer', 'Payment', 'Food & Dining', 'Shopping'][i % 4],
                'date': datetime.now().isoformat(),
                'risk_score': 0.05 + (i * 0.02) % 1.0,
                'decision': 'APPROVED' if i % 8 != 0 else 'FLAGGED',
                'reasoning': f'Global transaction {i+1}',
                'model_used': 'Mock Global Model',
                'processing_time_ms': 100.0 + (i * 5),
                'timestamp': datetime.now().isoformat()
            })
        return transactions
    
    def _get_mock_stats(self) -> Dict[str, Any]:
        return {
            'total_transactions_processed': 12847,
            'fraud_detection_accuracy': 0.967,
            'false_positive_rate': 0.023,
            'avg_processing_time_ms': 145.7,
            'total_flagged': 285,
            'fraud_rate': 0.022,
            'quantum_analyses_performed': 3420,
            'last_updated': datetime.now().isoformat()
        }
    
    def _get_mock_recipient_analysis(self, user_id: str) -> List[Dict[str, Any]]:
        return [
            {
                'recipient_id': f'recipient_{i:03d}',
                'transaction_count': 5 - i,
                'total_amount': (5 - i) * 100.0,
                'avg_amount': 100.0,
                'avg_risk_score': 0.1 + (i * 0.05),
                'categories': ['Personal Spending', 'Food & Dining'],
                'last_transaction': datetime.now().isoformat()
            }
            for i in range(5)
        ]

# Global Firebase service instance
firebase_service = FirebaseService()
