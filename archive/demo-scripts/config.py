# Q-Secure Configuration
# Fraud Detection System Thresholds and Constants

# Risk Thresholds
LOW_RISK_THRESHOLD = 0.30
MEDIUM_RISK_THRESHOLD = 0.70

# ECS (Expected Category Set) Behavioral Penalty
ECS_PENALTY = 0.40

# Risk Categories
RISK_APPROVED = "✅ APPROVED"
RISK_ESCALATED = "⚠ ESCALATED TO QDS"
RISK_FLAGGED = "🚨 IMMEDIATE FLAG"

# Classical Model Settings
CLASSICAL_MODEL_FEATURES = ['amount', 'hour', 'category_encoded']
ISOLATION_FOREST_CONTAMINATION = 0.1

# Quantum Model Settings
QUANTUM_FEATURE_DIM = 2
QUANTUM_REPS = 2
QUANTUM_SAMPLES = 100

# Output Settings
VERBOSE = True
LOG_DECISIONS = True

print("Q-Secure Configuration Loaded")
print(f"Thresholds: LOW ≤ {LOW_RISK_THRESHOLD}, MEDIUM ≤ {MEDIUM_RISK_THRESHOLD}")
