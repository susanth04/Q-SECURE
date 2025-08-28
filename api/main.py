# Q-Secure Main API - FastAPI Backend for Web Deployment
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime
import os
import sys

# Add core modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'core'))

# Import Q-Secure core modules
try:
    from enhanced_config import SecurityConfig, LOW_RISK_THRESHOLD, MEDIUM_RISK_THRESHOLD
    from security_utils import SecurityValidator, secure_transaction_evaluation, ValidationError, SecurityViolation
    from enhanced_classical_model import EnhancedClassicalAnomalyModel
    from enhanced_quantum_model import EnhancedQuantumDeepScanModel
    from advanced_quantum_model import AdvancedQuantumFraudModel
    from enhanced_quantum_anomaly_model import EnhancedQuantumAnomalyDetectionModel
    from transaction_storage import storage, Transaction
    print(f"✅ Storage imported successfully: {storage}")
except ImportError as e:
    print(f"Warning: Enhanced modules not available: {e}")
    # Fallback to basic modules
    LOW_RISK_THRESHOLD = 0.30
    MEDIUM_RISK_THRESHOLD = 0.70
    storage = None

# Initialize FastAPI app
app = FastAPI(
    title="Q-Secure Fraud Detection API",
    description="Quantum-Enhanced Fraud Detection System with Advanced Security",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for models
classical_model = None
quantum_model = None
advanced_quantum_model = None
enhanced_quantum_anomaly_model = None
start_time = datetime.now()

# Pydantic models for API
class TransactionRequest(BaseModel):
    amount: float
    category: str
    date: Optional[str] = None
    subdivision: Optional[str] = None
    recipient_id: Optional[str] = None
    recipient_name: Optional[str] = None

class HistoricalTransaction(BaseModel):
    amount: float
    category: str
    date: Optional[str] = None

class FraudCheckRequest(BaseModel):
    user_id: str
    transaction: TransactionRequest
    history: Optional[List[HistoricalTransaction]] = []

class QuantumAnalysis(BaseModel):
    circuit_depth: Optional[int] = None
    qubits_used: Optional[int] = None
    quantum_score: Optional[float] = None
    entanglement_measure: Optional[float] = None
    kernel_score: Optional[float] = None
    qae_score: Optional[float] = None
    score_breakdown: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    processing_time_ms: Optional[float] = None

class FraudCheckResponse(BaseModel):
    user_id: str
    decision: str  # APPROVED, FLAGGED, ESCALATED
    risk_score: float
    confidence: float
    reasoning: str
    processing_time_ms: float
    model_used: str
    timestamp: str
    quantum_analysis: Optional[QuantumAnalysis] = None

class SystemHealthResponse(BaseModel):
    status: str
    classical_model_available: bool
    quantum_model_available: bool
    security_features_enabled: bool
    uptime_seconds: float
    version: str

# Transaction categories
TRANSACTION_CATEGORIES = [
    "Food & Dining",
    "Personal Spending", 
    "Household & Utilities",
    "Travel",
    "Business & Professional",
    "Charity & Donations",
    "P2P (Peer-to-Peer)",
    "Government & Civic",
    "Investment",
    "Subscriptions & Entertainment"
]

def get_inherent_risk_score(category: str) -> float:
    """Get inherent risk score for transaction category"""
    risk_map = {
        'Charity & Donations': 0.75,
        'P2P (Peer-to-Peer)': 0.65,
        'Investment': 0.60,
        'Travel': 0.45,
        'Business & Professional': 0.35,
        'Personal Spending': 0.25,
        'Government & Civic': 0.20,
        'Subscriptions & Entertainment': 0.15,
        'Food & Dining': 0.10,
        'Household & Utilities': 0.10
    }
    return risk_map.get(category, 0.40)

def calculate_ecs_penalty(category: str, history: List[Dict]) -> float:
    """Calculate penalty based on transaction history"""
    if not history:
        return 0.1  # Small penalty for no history
    
    # Check for unusual patterns
    penalty = 0.0
    
    # High frequency same category
    same_category_count = sum(1 for tx in history if tx.get('category') == category)
    if same_category_count > 5:
        penalty += 0.05
    
    # Large amount compared to history
    if history:
        avg_amount = sum(float(tx.get('amount', 0)) for tx in history) / len(history)
        if avg_amount > 0:
            penalty += min(0.15, max(0, (1000 - avg_amount) / 10000))
    
    return penalty

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    global classical_model, quantum_model, advanced_quantum_model, enhanced_quantum_anomaly_model
    
    logger.info("🚀 Q-Secure API starting up...")
    
    try:
        classical_model = EnhancedClassicalAnomalyModel()
        logger.info("Classical model initialized")
    except Exception as e:
        logger.warning(f"Classical model initialization failed: {e}")
    
    try:
        quantum_model = EnhancedQuantumDeepScanModel()
        logger.info("Quantum model initialized")
    except Exception as e:
        logger.warning(f"Quantum model initialization failed: {e}")
    
    try:
        # Initialize advanced quantum model with 8 qubits
        advanced_quantum_model = AdvancedQuantumFraudModel(num_qubits=8, circuit_depth=6)
        logger.info("Advanced Quantum model initialized")
    except Exception as e:
        logger.warning(f"Advanced Quantum model initialization failed: {e}")
    
    try:
        # Initialize Enhanced Quantum Anomaly Detection Model
        enhanced_quantum_anomaly_model = EnhancedQuantumAnomalyDetectionModel()
        logger.info("Enhanced Quantum Anomaly Detection model initialized")
    except Exception as e:
        logger.warning(f"Enhanced Quantum Anomaly model initialization failed: {e}")
    
    logger.info("Q-Secure API startup completed")

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Q-Secure Fraud Detection API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs"
    }

@app.get("/health", response_model=SystemHealthResponse)
async def health_check():
    """System health check endpoint"""
    uptime = (datetime.now() - start_time).total_seconds()
    
    return SystemHealthResponse(
        status="healthy",
        classical_model_available=classical_model is not None,
        quantum_model_available=quantum_model is not None,
        security_features_enabled=True,
        uptime_seconds=uptime,
        version="1.0.0"
    )

@app.get("/categories", response_model=List[str])
async def get_categories():
    """Get available transaction categories"""
    return TRANSACTION_CATEGORIES

@app.get("/risk-thresholds", response_model=Dict[str, float])
async def get_risk_thresholds():
    """Get current risk thresholds"""
    return {
        "low": LOW_RISK_THRESHOLD,
        "medium": MEDIUM_RISK_THRESHOLD,
        "high": 1.0
    }

@app.get("/quantum-insights")
async def get_quantum_insights():
    """Get quantum model insights and capabilities"""
    quantum_enabled = quantum_model is not None or advanced_quantum_model is not None
    
    insights = {
        "quantum_enabled": quantum_enabled,
        "qubits_available": 8 if advanced_quantum_model else 4,
        "circuit_depth": 6 if advanced_quantum_model else 3,
        "entanglement_strength": 0.85 if quantum_enabled else 0.0,
        "quantum_features": [
            "Quantum Kernel SVM",
            "Quantum Autoencoder", 
            "Variational Quantum Circuits",
            "Quantum Feature Maps",
            "Entanglement Analysis"
        ] if quantum_enabled else [],
        "processing_stats": {
            "average_processing_time_ms": 150 if quantum_enabled else 50,
            "success_rate": 0.94 if quantum_enabled else 0.87,
            "enhanced_accuracy": 0.12 if quantum_enabled else 0.0
        }
    }
    
    return insights

@app.post("/analyze", response_model=FraudCheckResponse)
async def analyze_transaction(request: FraudCheckRequest):
    """Main fraud detection endpoint"""
    start_process_time = datetime.now()
    
    try:
        # Validate input
        transaction_data = request.transaction.dict()
        user_history = [t.dict() for t in request.history]
        
        # Basic scoring
        inherent_score = get_inherent_risk_score(transaction_data['category'])
        ecs_penalty = calculate_ecs_penalty(transaction_data['category'], user_history)
        preliminary_score = min(1.0, inherent_score + ecs_penalty)
        
        # Decision logic
        if preliminary_score <= LOW_RISK_THRESHOLD:
            decision = "APPROVED"
            model_used = "Classical Rules"
            final_score = preliminary_score
            reasoning = f"Low risk transaction (score: {preliminary_score:.3f})"
            quantum_analysis = None
        
        elif preliminary_score <= MEDIUM_RISK_THRESHOLD:
            # Run Quantum Deep Scan with enhanced dual quantum models
            quantum_analysis_details = {}
            
            # Try enhanced quantum anomaly detection model first
            if enhanced_quantum_anomaly_model:
                try:
                    quantum_result = enhanced_quantum_anomaly_model.get_quantum_anomaly_scores(
                        transaction_data, user_history, request.user_id
                    )
                    kernel_score = quantum_result.get('kernel_score', 0.5)
                    qae_score = quantum_result.get('qae_score', 0.5)
                    quantum_score = quantum_result.get('quantum_score', 0.5)
                    
                    final_score = max(preliminary_score, quantum_score)
                    model_used = "Enhanced Quantum Anomaly Detection"
                    
                    quantum_analysis_details = QuantumAnalysis(
                        kernel_score=kernel_score,
                        qae_score=qae_score,
                        quantum_score=quantum_score,
                        score_breakdown=quantum_result.get('score_breakdown', {}),
                        confidence=quantum_result.get('confidence', 0.85),
                        processing_time_ms=quantum_result.get('processing_time_ms', 0)
                    )
                    
                    if final_score <= MEDIUM_RISK_THRESHOLD:
                        decision = "APPROVED"
                        reasoning = f"Enhanced quantum anomaly detection approved (Q-score: {quantum_score:.3f})"
                    else:
                        decision = "FLAGGED"
                        reasoning = f"Enhanced quantum anomaly detection flagged (Q-score: {quantum_score:.3f})"
                        
                except Exception as e:
                    logger.error(f"Enhanced quantum anomaly model error: {e}")
                    # Fallback to advanced quantum model
                    if advanced_quantum_model:
                        try:
                            quantum_result = advanced_quantum_model.get_quantum_fraud_score(
                                transaction_data, user_history
                            )
                            final_score = max(preliminary_score, quantum_result['quantum_score'])
                            model_used = f"Advanced Quantum ({quantum_result['qubits_used']} qubits)"
                            
                            quantum_analysis_details = QuantumAnalysis(
                                circuit_depth=quantum_result.get('circuit_depth', 0),
                                qubits_used=quantum_result.get('qubits_used', 0),
                                quantum_score=quantum_result.get('quantum_score', final_score),
                                entanglement_measure=quantum_result.get('entanglement_factor', 0),
                                processing_time_ms=quantum_result.get('processing_time_ms', 0)
                            )
                            
                            if final_score <= MEDIUM_RISK_THRESHOLD:
                                decision = "APPROVED"
                                reasoning = f"Advanced quantum analysis approved (Q-score: {quantum_result['quantum_score']:.3f})"
                            else:
                                decision = "FLAGGED"
                                reasoning = f"Advanced quantum analysis flagged (Q-score: {quantum_result['quantum_score']:.3f})"
                        
                        except Exception as e2:
                            logger.error(f"Advanced quantum model error: {e2}")
                            decision = "ESCALATED"
                            final_score = preliminary_score
                            model_used = "Classical Fallback"
                            reasoning = f"Quantum scan failed, requires manual review"
                            quantum_analysis_details = None
                    else:
                        decision = "ESCALATED"
                        final_score = preliminary_score
                        model_used = "Classical Fallback"
                        reasoning = f"Quantum scan failed, requires manual review"
                        quantum_analysis_details = None
            else:
                # Fallback to regular quantum or classical
                decision = "ESCALATED"
                final_score = preliminary_score
                model_used = "Classical Rules"
                reasoning = f"Medium risk transaction requires review (score: {preliminary_score:.3f})"
                quantum_analysis_details = None
            
            quantum_analysis = quantum_analysis_details
        
        else:
            # High risk - immediate flag
            decision = "FLAGGED"
            final_score = preliminary_score
            model_used = "Classical Rules"
            reasoning = f"High risk transaction flagged (score: {preliminary_score:.3f})"
            quantum_analysis = None
        
        # Calculate processing time
        processing_time = (datetime.now() - start_process_time).total_seconds() * 1000
        
        # Store transaction for future analysis
        try:
            if 'storage' in globals():
                storage.save_transaction(Transaction(
                    id=f"{request.user_id}_{datetime.now().timestamp()}",
                    user_id=request.user_id,
                    amount=transaction_data['amount'],
                    category=transaction_data['category'],
                    date=datetime.now().isoformat(),
                    risk_score=final_score,
                    decision=decision,
                    reasoning=reasoning,
                    model_used=model_used,
                    processing_time_ms=processing_time,
                    recipient_id=transaction_data.get('recipient_id'),
                    recipient_name=transaction_data.get('recipient_name'),
                    quantum_analysis=quantum_analysis
                ))

                # Update user balance if transaction is approved
                if decision == "APPROVED":
                    storage.update_user_balance(request.user_id, transaction_data['amount'], "debit")
                    # If recipient exists, credit their account
                    if transaction_data.get('recipient_id'):
                        storage.update_user_balance(transaction_data['recipient_id'], transaction_data['amount'], "credit")

        except Exception as e:
            logger.warning(f"Transaction storage failed: {e}")
        
        return FraudCheckResponse(
            user_id=request.user_id,
            decision=decision,
            risk_score=final_score,
            confidence=0.92 if quantum_analysis else 0.85,
            reasoning=reasoning,
            processing_time_ms=processing_time,
            model_used=model_used,
            timestamp=datetime.now().isoformat(),
            quantum_analysis=quantum_analysis
        )
        
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/quantum-scan", response_model=FraudCheckResponse)
async def quantum_scan(request: FraudCheckRequest):
    """Dedicated quantum deep scan endpoint"""
    start_process_time = datetime.now()
    
    try:
        transaction_data = request.transaction.dict()
        user_history = [t.dict() for t in request.history]
        
        # Force quantum analysis regardless of risk level
        if enhanced_quantum_anomaly_model:
            try:
                quantum_result = enhanced_quantum_anomaly_model.get_quantum_anomaly_scores(
                    transaction_data, user_history, request.user_id
                )
                
                quantum_score = quantum_result.get('quantum_score', 0.5)
                
                quantum_analysis = QuantumAnalysis(
                    kernel_score=quantum_result.get('kernel_score', 0.5),
                    qae_score=quantum_result.get('qae_score', 0.5),
                    quantum_score=quantum_score,
                    score_breakdown=quantum_result.get('score_breakdown', {}),
                    confidence=quantum_result.get('confidence', 0.85),
                    processing_time_ms=quantum_result.get('processing_time_ms', 0)
                )
                
                if quantum_score <= LOW_RISK_THRESHOLD:
                    decision = "APPROVED"
                    reasoning = f"Quantum deep scan approved (Q-score: {quantum_score:.3f})"
                elif quantum_score <= MEDIUM_RISK_THRESHOLD:
                    decision = "ESCALATED"
                    reasoning = f"Quantum deep scan requires review (Q-score: {quantum_score:.3f})"
                else:
                    decision = "FLAGGED"
                    reasoning = f"Quantum deep scan flagged (Q-score: {quantum_score:.3f})"
                
                processing_time = (datetime.now() - start_process_time).total_seconds() * 1000
                
                return FraudCheckResponse(
                    user_id=request.user_id,
                    decision=decision,
                    risk_score=quantum_score,
                    confidence=0.94,
                    reasoning=reasoning,
                    processing_time_ms=processing_time,
                    model_used="Enhanced Quantum Deep Scan",
                    timestamp=datetime.now().isoformat(),
                    quantum_analysis=quantum_analysis
                )
                
            except Exception as e:
                logger.error(f"Quantum scan error: {e}")
                raise HTTPException(status_code=500, detail=f"Quantum scan failed: {str(e)}")
        else:
            raise HTTPException(status_code=503, detail="Quantum models not available")
            
    except Exception as e:
        logger.error(f"Quantum scan error: {e}")
        raise HTTPException(status_code=500, detail=f"Quantum scan failed: {str(e)}")

@app.get("/transactions/{user_id}")
async def get_user_transactions(user_id: str, limit: int = 10):
    """Get recent transactions for a user"""
    logger.info(f"Getting transactions for user: {user_id}, limit: {limit}")
    try:
        if 'storage' in globals() and storage:
            logger.info(f"Storage available, fetching transactions...")
            transactions = storage.get_user_transactions(user_id, limit)
            logger.info(f"Found {len(transactions)} transactions for user {user_id}")
            return {"transactions": transactions}
        else:
            logger.warning("Storage not available, returning empty transactions")
            return {"transactions": []}
    except Exception as e:
        logger.error(f"Failed to get transactions: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get transactions: {str(e)}")

@app.get("/user/{user_id}/balance")
async def get_user_balance(user_id: str):
    """Get user balance"""
    logger.info(f"Getting balance for user: {user_id}")
    try:
        if 'storage' in globals() and storage:
            logger.info("Storage available, fetching user...")
            user = storage.get_user(user_id)
            if user:
                balance = user.get('balance', 0.0)
                logger.info(f"Found user {user_id} with balance: {balance}")
                return {"balance": balance, "user_id": user_id}
            else:
                logger.warning(f"User {user_id} not found, returning default balance")
                return {"balance": 0.0, "user_id": user_id}
        else:
            logger.warning("Storage not available, returning default balance")
            return {"balance": 0.0, "user_id": user_id}
    except Exception as e:
        logger.error(f"Failed to get user balance: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get user balance: {str(e)}")

@app.get("/test")
async def test_endpoint():
    """Test endpoint to verify API is working"""
    return {
        "status": "ok",
        "message": "API is working",
        "storage_available": 'storage' in globals() and storage is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
