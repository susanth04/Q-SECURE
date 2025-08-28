"""
Q-Secure Fraud Detection Pipeline
Real-time multi-stage fraud detection with visual progress tracking
"""

import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple, Optional
import logging
import json
from dataclasses import dataclass
from enum import Enum

# Try to import numpy, use built-in statistics if not available
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    import statistics
    HAS_NUMPY = False

# Pipeline stage status
class StageStatus(Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    PASS = "PASS"
    FAIL = "FAIL"
    SKIPPED = "SKIPPED"
    ERROR = "ERROR"

@dataclass
class StageResult:
    """Result of a pipeline stage"""
    status: StageStatus
    score: float = 0.0
    reason: str = ""
    details: Dict[str, Any] = None
    processing_time_ms: float = 0.0
    
    def __post_init__(self):
        if self.details is None:
            self.details = {}

@dataclass
class PipelineResult:
    """Complete pipeline execution result"""
    transaction_id: str
    user_id: str
    stages: Dict[str, StageResult]
    final_decision: str  # APPROVED, ESCALATED, FLAGGED
    final_score: float
    total_processing_time_ms: float
    explanation: List[str]
    timestamp: str

class FraudDetectionPipeline:
    """
    Multi-stage fraud detection pipeline with real-time progress tracking
    """
    
    def __init__(self, classical_model=None, quantum_model=None, advanced_quantum_model=None):
        self.classical_model = classical_model
        self.quantum_model = quantum_model
        self.advanced_quantum_model = advanced_quantum_model
        self.logger = logging.getLogger(__name__)
        
        # Risk thresholds
        self.LOW_RISK = 0.30
        self.MEDIUM_RISK = 0.70
        
        # Behavioral analysis parameters
        self.UNUSUAL_TIME_HOURS = [0, 1, 2, 3, 4, 5, 22, 23]  # Late night/early morning
        self.LARGE_AMOUNT_THRESHOLD = 5000  # USD
        self.FREQUENCY_THRESHOLD = 10  # transactions per day
        
    def execute_pipeline(self, transaction_data: Dict, user_history: List[Dict], 
                        user_id: str, transaction_id: str = None) -> PipelineResult:
        """
        Execute the complete fraud detection pipeline
        """
        if not transaction_id:
            transaction_id = f"tx_{uuid.uuid4().hex[:8]}"
            
        start_time = time.time()
        
        # Initialize pipeline stages
        stages = {
            "review": StageResult(StageStatus.PENDING),
            "classical": StageResult(StageStatus.PENDING),
            "behavioral": StageResult(StageStatus.PENDING),
            "quantum": StageResult(StageStatus.PENDING),
            "decision": StageResult(StageStatus.PENDING)
        }
        
        explanation = []
        
        try:
            # Stage 1: Initial Review
            self.logger.info(f"Starting pipeline for transaction {transaction_id}")
            stages["review"] = self.review_stage(transaction_data)
            
            if stages["review"].status == StageStatus.FAIL:
                return self._create_failed_result(transaction_id, user_id, stages, 
                                                "Failed initial review", start_time)
            
            # Stage 2: Classical Analysis
            stages["classical"] = self.classical_stage(transaction_data, user_history)
            classical_score = stages["classical"].score
            explanation.extend(stages["classical"].details.get("reasons", []))
            
            # Stage 3: Behavioral Analysis
            stages["behavioral"] = self.behavioral_stage(transaction_data, user_history)
            behavioral_score = stages["behavioral"].score
            explanation.extend(stages["behavioral"].details.get("reasons", []))
            
            # Combine classical and behavioral scores
            combined_score = max(classical_score, behavioral_score)
            
            # Stage 4: Quantum Analysis (conditional)
            quantum_score = combined_score
            if self.MEDIUM_RISK <= combined_score < 0.85:  # Only for medium risk
                stages["quantum"] = self.quantum_stage(transaction_data, user_history)
                if stages["quantum"].status == StageStatus.PASS:
                    quantum_score = max(combined_score, stages["quantum"].score)
                    explanation.extend(stages["quantum"].details.get("reasons", []))
                else:
                    explanation.append("Quantum analysis unavailable, using classical results")
            else:
                stages["quantum"] = StageResult(
                    StageStatus.SKIPPED, 
                    reason="Score outside quantum analysis range"
                )
                explanation.append("Quantum analysis skipped - score outside range")
            
            # Stage 5: Final Decision
            final_score = quantum_score
            stages["decision"] = self.decision_stage(final_score, explanation)
            final_decision = stages["decision"].details.get("decision", "ESCALATED")
            
            total_time = (time.time() - start_time) * 1000
            
            return PipelineResult(
                transaction_id=transaction_id,
                user_id=user_id,
                stages=stages,
                final_decision=final_decision,
                final_score=final_score,
                total_processing_time_ms=total_time,
                explanation=explanation,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"Pipeline execution failed: {e}")
            return self._create_error_result(transaction_id, user_id, stages, str(e), start_time)
    
    def review_stage(self, transaction_data: Dict) -> StageResult:
        """
        Stage 1: Initial Review - Basic validation and sanity checks
        """
        start_time = time.time()
        
        try:
            reasons = []
            
            # Check required fields
            required_fields = ["amount", "category"]
            for field in required_fields:
                if field not in transaction_data:
                    return StageResult(
                        StageStatus.FAIL,
                        reason=f"Missing required field: {field}",
                        processing_time_ms=(time.time() - start_time) * 1000
                    )
            
            # Validate amount
            amount = float(transaction_data.get("amount", 0))
            if amount <= 0:
                return StageResult(
                    StageStatus.FAIL,
                    reason="Invalid amount: must be positive",
                    processing_time_ms=(time.time() - start_time) * 1000
                )
            
            if amount > 1000000:  # $1M limit
                return StageResult(
                    StageStatus.FAIL,
                    reason="Amount exceeds maximum limit ($1,000,000)",
                    processing_time_ms=(time.time() - start_time) * 1000
                )
            
            # Validate category
            category = transaction_data.get("category", "").strip()
            if not category:
                return StageResult(
                    StageStatus.FAIL,
                    reason="Category cannot be empty",
                    processing_time_ms=(time.time() - start_time) * 1000
                )
            
            reasons.append("✓ Basic validation passed")
            reasons.append(f"✓ Amount: ${amount:,.2f}")
            reasons.append(f"✓ Category: {category}")
            
            return StageResult(
                StageStatus.PASS,
                score=0.0,
                reason="Basic validation completed successfully",
                details={"reasons": reasons, "validated_fields": required_fields},
                processing_time_ms=(time.time() - start_time) * 1000
            )
            
        except Exception as e:
            return StageResult(
                StageStatus.ERROR,
                reason=f"Review stage error: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )
    
    def classical_stage(self, transaction_data: Dict, user_history: List[Dict]) -> StageResult:
        """
        Stage 2: Classical Analysis - Inherent risk scoring + ECS penalty
        """
        start_time = time.time()
        
        try:
            category = transaction_data.get("category", "")
            amount = float(transaction_data.get("amount", 0))
            
            # Inherent risk scoring
            inherent_score = self._get_inherent_risk_score(category)
            
            # ECS (Expected Category Set) penalty
            ecs_penalty = self._calculate_ecs_penalty(category, user_history)
            
            # Amount-based risk adjustment
            amount_risk = min(0.3, amount / 50000)  # Up to 0.3 for amounts over $50k
            
            # Combine scores
            total_score = min(1.0, inherent_score + ecs_penalty + amount_risk)
            
            reasons = []
            reasons.append(f"✓ Category '{category}' inherent risk: {inherent_score:.3f}")
            
            if ecs_penalty > 0:
                reasons.append(f"⚠ Category not in user's expected set: +{ecs_penalty:.3f}")
            else:
                reasons.append("✓ Category matches user behavior pattern")
            
            if amount_risk > 0.1:
                reasons.append(f"⚠ Large amount risk adjustment: +{amount_risk:.3f}")
            
            reasons.append(f"→ Classical total score: {total_score:.3f}")
            
            return StageResult(
                StageStatus.PASS,
                score=total_score,
                reason=f"Classical analysis completed - score: {total_score:.3f}",
                details={
                    "reasons": reasons,
                    "inherent_score": inherent_score,
                    "ecs_penalty": ecs_penalty,
                    "amount_risk": amount_risk,
                    "breakdown": {
                        "category_risk": inherent_score,
                        "behavioral_penalty": ecs_penalty,
                        "amount_adjustment": amount_risk
                    }
                },
                processing_time_ms=(time.time() - start_time) * 1000
            )
            
        except Exception as e:
            return StageResult(
                StageStatus.ERROR,
                reason=f"Classical stage error: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )
    
    def behavioral_stage(self, transaction_data: Dict, user_history: List[Dict]) -> StageResult:
        """
        Stage 3: Behavioral/Contextual Analysis - Time, frequency, and pattern analysis
        """
        start_time = time.time()
        
        try:
            amount = float(transaction_data.get("amount", 0))
            current_time = datetime.now()
            
            behavioral_score = 0.0
            reasons = []
            
            # Time-based analysis
            time_risk = self._analyze_transaction_time(current_time)
            behavioral_score += time_risk
            
            if time_risk > 0:
                reasons.append(f"⚠ Unusual transaction time ({current_time.hour}:00): +{time_risk:.3f}")
            else:
                reasons.append("✓ Normal transaction time")
            
            # Amount anomaly detection
            amount_anomaly = self._detect_amount_anomaly(amount, user_history)
            behavioral_score += amount_anomaly
            
            if amount_anomaly > 0:
                reasons.append(f"⚠ Amount anomaly detected: +{amount_anomaly:.3f}")
            else:
                reasons.append("✓ Amount within normal range")
            
            # Frequency analysis
            frequency_risk = self._analyze_transaction_frequency(user_history, current_time)
            behavioral_score += frequency_risk
            
            if frequency_risk > 0:
                reasons.append(f"⚠ High transaction frequency: +{frequency_risk:.3f}")
            else:
                reasons.append("✓ Normal transaction frequency")
            
            behavioral_score = min(1.0, behavioral_score)
            reasons.append(f"→ Behavioral total score: {behavioral_score:.3f}")
            
            return StageResult(
                StageStatus.PASS,
                score=behavioral_score,
                reason=f"Behavioral analysis completed - score: {behavioral_score:.3f}",
                details={
                    "reasons": reasons,
                    "time_risk": time_risk,
                    "amount_anomaly": amount_anomaly,
                    "frequency_risk": frequency_risk
                },
                processing_time_ms=(time.time() - start_time) * 1000
            )
            
        except Exception as e:
            return StageResult(
                StageStatus.ERROR,
                reason=f"Behavioral stage error: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )
    
    def quantum_stage(self, transaction_data: Dict, user_history: List[Dict]) -> StageResult:
        """
        Stage 4: Quantum Analysis - Advanced quantum fraud detection
        """
        start_time = time.time()
        
        try:
            reasons = []
            
            # Try advanced quantum model first
            if self.advanced_quantum_model:
                try:
                    quantum_result = self.advanced_quantum_model.get_quantum_fraud_score(
                        transaction_data, user_history
                    )
                    
                    quantum_score = quantum_result.get('quantum_score', 0.5)
                    qubits_used = quantum_result.get('qubits_used', 0)
                    entanglement = quantum_result.get('entanglement_factor', 0)
                    
                    reasons.append(f"🔬 Advanced quantum analysis completed")
                    reasons.append(f"⚛️ Qubits used: {qubits_used}")
                    reasons.append(f"🔗 Entanglement factor: {entanglement:.3f}")
                    reasons.append(f"→ Quantum score: {quantum_score:.3f}")
                    
                    return StageResult(
                        StageStatus.PASS,
                        score=quantum_score,
                        reason=f"Advanced quantum analysis - score: {quantum_score:.3f}",
                        details={
                            "reasons": reasons,
                            "quantum_result": quantum_result,
                            "model_type": "advanced_quantum"
                        },
                        processing_time_ms=(time.time() - start_time) * 1000
                    )
                    
                except Exception as e:
                    reasons.append(f"⚠ Advanced quantum failed: {str(e)}")
            
            # Fallback to regular quantum model
            if self.quantum_model:
                try:
                    quantum_score = self.quantum_model.get_quantum_deep_scan_score(
                        transaction_data, user_history
                    )
                    
                    reasons.append("🔬 Quantum deep scan completed")
                    reasons.append(f"→ Quantum score: {quantum_score:.3f}")
                    
                    return StageResult(
                        StageStatus.PASS,
                        score=quantum_score,
                        reason=f"Quantum deep scan - score: {quantum_score:.3f}",
                        details={
                            "reasons": reasons,
                            "model_type": "quantum_deep_scan"
                        },
                        processing_time_ms=(time.time() - start_time) * 1000
                    )
                    
                except Exception as e:
                    reasons.append(f"⚠ Quantum deep scan failed: {str(e)}")
            
            # Classical fallback
            reasons.append("⚠ Quantum models unavailable, using classical fallback")
            classical_fallback_score = 0.5  # Neutral score
            
            return StageResult(
                StageStatus.PASS,
                score=classical_fallback_score,
                reason="Quantum analysis unavailable - classical fallback used",
                details={
                    "reasons": reasons,
                    "model_type": "classical_fallback"
                },
                processing_time_ms=(time.time() - start_time) * 1000
            )
            
        except Exception as e:
            return StageResult(
                StageStatus.ERROR,
                reason=f"Quantum stage error: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )
    
    def decision_stage(self, final_score: float, explanation: List[str]) -> StageResult:
        """
        Stage 5: Final Decision - Consolidate scores and make final decision
        """
        start_time = time.time()
        
        try:
            reasons = []
            
            # Make decision based on final score
            if final_score <= self.LOW_RISK:
                decision = "APPROVED"
                confidence = 0.95
                reasons.append(f"✅ APPROVED - Low risk score ({final_score:.3f})")
                reasons.append("Transaction proceeds without restrictions")
                
            elif final_score <= self.MEDIUM_RISK:
                decision = "APPROVED"
                confidence = 0.85
                reasons.append(f"✅ APPROVED - Medium risk score ({final_score:.3f})")
                reasons.append("Transaction approved with monitoring")
                
            else:
                if final_score >= 0.85:
                    decision = "FLAGGED"
                    confidence = 0.90
                    reasons.append(f"🚫 FLAGGED - High risk score ({final_score:.3f})")
                    reasons.append("Transaction blocked pending manual review")
                else:
                    decision = "ESCALATED"
                    confidence = 0.80
                    reasons.append(f"⚠️ ESCALATED - Elevated risk score ({final_score:.3f})")
                    reasons.append("Transaction requires additional verification")
            
            # Add summary of contributing factors
            reasons.append("📊 Decision factors:")
            for factor in explanation:
                if not factor.startswith("→") and not factor.startswith("📊"):
                    reasons.append(f"  • {factor}")
            
            return StageResult(
                StageStatus.PASS,
                score=final_score,
                reason=f"Final decision: {decision}",
                details={
                    "reasons": reasons,
                    "decision": decision,
                    "confidence": confidence,
                    "risk_level": "LOW" if final_score <= self.LOW_RISK else 
                                 "MEDIUM" if final_score <= self.MEDIUM_RISK else "HIGH"
                },
                processing_time_ms=(time.time() - start_time) * 1000
            )
            
        except Exception as e:
            return StageResult(
                StageStatus.ERROR,
                reason=f"Decision stage error: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )
    
    # Helper methods
    def _get_inherent_risk_score(self, category: str) -> float:
        """Get inherent risk score for transaction category"""
        risk_map = {
            'Charity & Donations': 0.9,
            'P2P (Peer-to-Peer)': 0.75,
            'Investment': 0.6,
            'Travel': 0.5,
            'Business & Professional': 0.4,
            'Personal Spending': 0.2,
            'Government & Civic': 0.25,
            'Subscriptions & Entertainment': 0.1,
            'Food & Dining': 0.1,
            'Household & Utilities': 0.05
        }
        return risk_map.get(category, 0.5)
    
    def _calculate_ecs_penalty(self, category: str, history: List[Dict]) -> float:
        """Calculate Expected Category Set penalty"""
        if not history or len(history) < 3:
            return 0.2  # Small penalty for users with limited history
        
        # Build user's expected categories
        user_categories = [tx.get('category', '') for tx in history]
        category_counts = {}
        for cat in user_categories:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        total = len(user_categories)
        threshold = max(1, total * 0.05)  # 5% threshold
        
        expected_categories = {cat for cat, count in category_counts.items() if count >= threshold}
        
        # Apply penalty if category not in expected set
        if category not in expected_categories and len(expected_categories) > 0:
            return 0.4
        
        return 0.0
    
    def _analyze_transaction_time(self, transaction_time: datetime) -> float:
        """Analyze if transaction time is unusual"""
        hour = transaction_time.hour
        
        # Late night/early morning transactions are riskier
        if hour in self.UNUSUAL_TIME_HOURS:
            return 0.2
        
        # Weekend late transactions
        if transaction_time.weekday() >= 5 and hour >= 22:
            return 0.15
        
        return 0.0
    
    def _detect_amount_anomaly(self, amount: float, history: List[Dict]) -> float:
        """Detect if transaction amount is anomalous"""
        if not history:
            # Large amounts with no history are suspicious
            return min(0.3, amount / 10000)
        
        # Calculate historical amount statistics
        amounts = [float(tx.get('amount', 0)) for tx in history if tx.get('amount')]
        if not amounts:
            return min(0.3, amount / 10000)
        
        if HAS_NUMPY:
            avg_amount = np.mean(amounts)
            std_amount = np.std(amounts) if len(amounts) > 1 else avg_amount * 0.5
        else:
            avg_amount = statistics.mean(amounts)
            std_amount = statistics.stdev(amounts) if len(amounts) > 1 else avg_amount * 0.5
        
        # Z-score based anomaly detection
        if std_amount > 0:
            z_score = abs((amount - avg_amount) / std_amount)
            if z_score > 3:  # More than 3 standard deviations
                return min(0.4, z_score / 10)
            elif z_score > 2:  # More than 2 standard deviations
                return min(0.2, z_score / 15)
        
        return 0.0
    
    def _analyze_transaction_frequency(self, history: List[Dict], current_time: datetime) -> float:
        """Analyze transaction frequency for suspicious patterns"""
        if not history:
            return 0.0
        
        # Count transactions in the last 24 hours
        one_day_ago = current_time - timedelta(days=1)
        recent_transactions = []
        
        for tx in history:
            tx_date = tx.get('date') or tx.get('timestamp')
            if tx_date:
                try:
                    if isinstance(tx_date, str):
                        tx_datetime = datetime.fromisoformat(tx_date.replace('Z', '+00:00'))
                    else:
                        tx_datetime = tx_date
                    
                    if tx_datetime >= one_day_ago:
                        recent_transactions.append(tx_datetime)
                except:
                    continue
        
        # High frequency penalty
        if len(recent_transactions) > self.FREQUENCY_THRESHOLD:
            return min(0.3, len(recent_transactions) / 50)
        
        return 0.0
    
    def _create_failed_result(self, transaction_id: str, user_id: str, stages: Dict, 
                            reason: str, start_time: float) -> PipelineResult:
        """Create a failed pipeline result"""
        return PipelineResult(
            transaction_id=transaction_id,
            user_id=user_id,
            stages=stages,
            final_decision="FLAGGED",
            final_score=1.0,
            total_processing_time_ms=(time.time() - start_time) * 1000,
            explanation=[reason],
            timestamp=datetime.now().isoformat()
        )
    
    def _create_error_result(self, transaction_id: str, user_id: str, stages: Dict, 
                           error: str, start_time: float) -> PipelineResult:
        """Create an error pipeline result"""
        return PipelineResult(
            transaction_id=transaction_id,
            user_id=user_id,
            stages=stages,
            final_decision="ESCALATED",
            final_score=0.8,
            total_processing_time_ms=(time.time() - start_time) * 1000,
            explanation=[f"Pipeline error: {error}"],
            timestamp=datetime.now().isoformat()
        )

# Utility function to convert pipeline result to API format
def pipeline_result_to_api_response(result: PipelineResult) -> Dict[str, Any]:
    """Convert PipelineResult to API response format"""
    return {
        "transaction_id": result.transaction_id,
        "user_id": result.user_id,
        "decision": result.final_decision,
        "risk_score": result.final_score,
        "processing_time_ms": result.total_processing_time_ms,
        "timestamp": result.timestamp,
        "explanation": result.explanation,
        "stages": {
            stage_name: {
                "status": stage.status.value,
                "score": stage.score,
                "reason": stage.reason,
                "details": stage.details,
                "processing_time_ms": stage.processing_time_ms
            }
            for stage_name, stage in result.stages.items()
        }
    }
