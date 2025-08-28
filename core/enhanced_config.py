# Q-Secure Enhanced Security Configuration
# Production-ready configuration with security enhancements

import os
import logging
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
import hashlib
import secrets

# Security Configuration
class SecurityConfig:
    """Enhanced security configuration for Q-Secure"""
    
    # Authentication & Authorization
    API_KEY_LENGTH = 32
    SESSION_TIMEOUT_MINUTES = 30
    MAX_LOGIN_ATTEMPTS = 3
    LOCKOUT_DURATION_MINUTES = 15
    
    # Rate Limiting
    MAX_REQUESTS_PER_MINUTE = 100
    MAX_TRANSACTIONS_PER_USER_PER_HOUR = 50
    
    # Data Protection
    ENCRYPTION_KEY = os.getenv('Q_SECURE_ENCRYPTION_KEY', Fernet.generate_key())
    PII_FIELDS = ['user_id', 'account_number', 'card_number']
    AUDIT_RETENTION_DAYS = 90
    
    # Model Security
    MODEL_VERSION_CONTROL = True
    MODEL_INTEGRITY_CHECK = True
    QUANTUM_CIRCUIT_VALIDATION = True
    
    # Monitoring & Alerting
    ANOMALY_THRESHOLD_ALERTS = True
    FAILED_AUTH_ALERTS = True
    SYSTEM_HEALTH_MONITORING = True

# Risk Thresholds (with dynamic adjustment capability)
LOW_RISK_THRESHOLD = float(os.getenv('LOW_RISK_THRESHOLD', 0.30))
MEDIUM_RISK_THRESHOLD = float(os.getenv('MEDIUM_RISK_THRESHOLD', 0.70))
HIGH_RISK_THRESHOLD = float(os.getenv('HIGH_RISK_THRESHOLD', 0.90))

# Enhanced ECS Configuration
ECS_PENALTY = float(os.getenv('ECS_PENALTY', 0.40))
ECS_MIN_HISTORY_TRANSACTIONS = int(os.getenv('ECS_MIN_HISTORY', 10))
ECS_DECAY_FACTOR = 0.95  # Weight recent transactions more heavily

# Quantum Security
QUANTUM_ENCRYPTION_ENABLED = os.getenv('QUANTUM_ENCRYPTION', 'true').lower() == 'true'
QUANTUM_CIRCUIT_MAX_DEPTH = int(os.getenv('QUANTUM_MAX_DEPTH', 10))
QUANTUM_NOISE_SIMULATION = os.getenv('QUANTUM_NOISE', 'false').lower() == 'true'

# Logging Configuration
LOGGING_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
AUDIT_LOG_FILE = os.getenv('AUDIT_LOG_FILE', 'q_secure_audit.log')
SECURITY_LOG_FILE = os.getenv('SECURITY_LOG_FILE', 'q_secure_security.log')

# Production Safety
PRODUCTION_MODE = os.getenv('PRODUCTION_MODE', 'false').lower() == 'true'
DEBUG_MODE = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
SAFE_MODE = os.getenv('SAFE_MODE', 'true').lower() == 'true'

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOGGING_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(AUDIT_LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('Q-Secure')

if PRODUCTION_MODE:
    logger.info("🔒 Q-Secure started in PRODUCTION mode")
else:
    logger.info("🔧 Q-Secure started in DEVELOPMENT mode")

print("🔒 Q-Secure Enhanced Security Configuration Loaded")
print(f"🛡️ Security Level: {'PRODUCTION' if PRODUCTION_MODE else 'DEVELOPMENT'}")
print(f"🔐 Encryption: {'ENABLED' if SecurityConfig.ENCRYPTION_KEY else 'DISABLED'}")
print(f"⚛️ Quantum Security: {'ENABLED' if QUANTUM_ENCRYPTION_ENABLED else 'DISABLED'}")
