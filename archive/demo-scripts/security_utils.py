# Q-Secure Enhanced Security Utils
# Production-ready security utilities and validators

import re
import hashlib
import hmac
import time
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

# Security Logger
security_logger = logging.getLogger('Q-Secure-Security')

class SecurityLevel(Enum):
    """Security risk levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

class SecurityViolation(Exception):
    """Custom exception for security violations"""
    pass

@dataclass
class SecurityEvent:
    """Security event data structure"""
    timestamp: datetime
    event_type: str
    severity: SecurityLevel
    user_id: Optional[str]
    ip_address: Optional[str]
    details: Dict[str, Any]
    
class SecurityValidator:
    """Enhanced input validation and security checks"""
    
    # Input validation patterns
    USER_ID_PATTERN = re.compile(r'^[a-zA-Z0-9_-]{3,50}$')
    AMOUNT_PATTERN = re.compile(r'^\d+(\.\d{1,2})?$')
    CATEGORY_PATTERN = re.compile(r'^[a-zA-Z0-9\s&()-]{1,100}$')
    DATE_PATTERN = re.compile(r'^\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?$')
    
    # Security limits
    MAX_AMOUNT = 1000000.0  # $1M max transaction
    MAX_HISTORY_SIZE = 10000  # Max transactions in history
    MAX_STRING_LENGTH = 1000
    
    @staticmethod
    def validate_user_id(user_id: str) -> bool:
        """Validate user ID format and security"""
        if not user_id or not isinstance(user_id, str):
            raise ValidationError("User ID must be a non-empty string")
        
        if len(user_id) > 50:
            raise ValidationError("User ID too long")
        
        if not SecurityValidator.USER_ID_PATTERN.match(user_id):
            raise ValidationError("User ID contains invalid characters")
        
        # Check for SQL injection patterns
        sql_patterns = ['select', 'insert', 'update', 'delete', 'drop', 'union', '--', ';']
        user_id_lower = user_id.lower()
        for pattern in sql_patterns:
            if pattern in user_id_lower:
                raise SecurityViolation(f"Potential SQL injection detected in user_id: {pattern}")
        
        return True
    
    @staticmethod
    def validate_transaction_amount(amount) -> float:
        """Validate and sanitize transaction amount"""
        try:
            if isinstance(amount, str):
                # Remove any currency symbols and whitespace
                amount = re.sub(r'[$,\s]', '', amount)
                
            amount_float = float(amount)
            
            if amount_float < 0:
                raise ValidationError("Transaction amount cannot be negative")
            
            if amount_float > SecurityValidator.MAX_AMOUNT:
                raise SecurityViolation(f"Transaction amount exceeds maximum limit: ${SecurityValidator.MAX_AMOUNT:,.2f}")
            
            # Check for suspicious round numbers (potential testing)
            if amount_float > 1000 and amount_float % 1000 == 0:
                security_logger.warning(f"Suspicious round amount detected: ${amount_float:,.2f}")
            
            return round(amount_float, 2)
            
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid transaction amount format: {amount}")
    
    @staticmethod
    def validate_category(category: str) -> str:
        """Validate transaction category"""
        if not category or not isinstance(category, str):
            raise ValidationError("Category must be a non-empty string")
        
        category = category.strip()
        
        if len(category) > 100:
            raise ValidationError("Category name too long")
        
        if not SecurityValidator.CATEGORY_PATTERN.match(category):
            raise ValidationError("Category contains invalid characters")
        
        # Sanitize potential XSS
        dangerous_chars = ['<', '>', '"', "'", '&', 'script', 'javascript']
        category_lower = category.lower()
        for char in dangerous_chars:
            if char in category_lower:
                raise SecurityViolation(f"Potentially dangerous content in category: {char}")
        
        return category
    
    @staticmethod
    def validate_transaction_data(transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive transaction validation"""
        validated = {}
        
        # Required fields
        required_fields = ['amount', 'category']
        for field in required_fields:
            if field not in transaction:
                raise ValidationError(f"Missing required field: {field}")
        
        # Validate each field
        validated['amount'] = SecurityValidator.validate_transaction_amount(transaction['amount'])
        validated['category'] = SecurityValidator.validate_category(transaction['category'])
        
        # Optional fields
        if 'date' in transaction:
            validated['date'] = SecurityValidator.validate_date(transaction['date'])
        else:
            validated['date'] = datetime.now().isoformat()
        
        if 'subdivision' in transaction:
            validated['subdivision'] = SecurityValidator.validate_category(transaction['subdivision'])
        
        # Add security metadata
        validated['_validated_at'] = datetime.now().isoformat()
        validated['_validation_hash'] = SecurityValidator._compute_hash(str(validated))
        
        return validated
    
    @staticmethod
    def validate_date(date_input) -> str:
        """Validate date input"""
        if isinstance(date_input, datetime):
            return date_input.isoformat()
        
        if not isinstance(date_input, str):
            raise ValidationError("Date must be string or datetime object")
        
        # Try to parse the date
        try:
            parsed_date = datetime.fromisoformat(date_input.replace('Z', '+00:00'))
            
            # Check if date is reasonable (not too far in past/future)
            now = datetime.now()
            if parsed_date > now + timedelta(days=1):
                raise ValidationError("Transaction date cannot be in the future")
            
            if parsed_date < now - timedelta(days=365*5):  # 5 years ago
                raise ValidationError("Transaction date too far in the past")
            
            return parsed_date.isoformat()
            
        except ValueError:
            raise ValidationError(f"Invalid date format: {date_input}")
    
    @staticmethod
    def validate_user_history(history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate user transaction history"""
        if not isinstance(history, list):
            raise ValidationError("User history must be a list")
        
        if len(history) > SecurityValidator.MAX_HISTORY_SIZE:
            raise ValidationError(f"User history too large: {len(history)} > {SecurityValidator.MAX_HISTORY_SIZE}")
        
        validated_history = []
        for i, transaction in enumerate(history):
            try:
                validated_transaction = SecurityValidator.validate_transaction_data(transaction)
                validated_history.append(validated_transaction)
            except (ValidationError, SecurityViolation) as e:
                security_logger.warning(f"Invalid transaction in history at index {i}: {e}")
                # Skip invalid transactions rather than fail completely
                continue
        
        return validated_history
    
    @staticmethod
    def _compute_hash(data: str) -> str:
        """Compute SHA-256 hash for data integrity"""
        return hashlib.sha256(data.encode('utf-8')).hexdigest()

class RateLimiter:
    """Rate limiting for API calls and user actions"""
    
    def __init__(self):
        self.request_counts = {}  # IP -> [(timestamp, count)]
        self.user_counts = {}     # user_id -> [(timestamp, count)]
    
    def check_rate_limit(self, identifier: str, limit: int, window_minutes: int = 1) -> bool:
        """Check if identifier is within rate limits"""
        now = time.time()
        window_start = now - (window_minutes * 60)
        
        # Clean old entries
        if identifier in self.request_counts:
            self.request_counts[identifier] = [
                (ts, count) for ts, count in self.request_counts[identifier]
                if ts > window_start
            ]
        
        # Count requests in current window
        current_count = sum(count for _, count in self.request_counts.get(identifier, []))
        
        if current_count >= limit:
            security_logger.warning(f"Rate limit exceeded for {identifier}: {current_count}/{limit}")
            return False
        
        # Add current request
        if identifier not in self.request_counts:
            self.request_counts[identifier] = []
        self.request_counts[identifier].append((now, 1))
        
        return True

class SecurityMonitor:
    """Security monitoring and alerting"""
    
    def __init__(self):
        self.security_events = []
        self.failed_attempts = {}  # user_id -> count
    
    def log_security_event(self, event_type: str, severity: SecurityLevel, 
                          user_id: str = None, details: Dict = None):
        """Log a security event"""
        event = SecurityEvent(
            timestamp=datetime.now(),
            event_type=event_type,
            severity=severity,
            user_id=user_id,
            ip_address=None,  # Would be populated from request context
            details=details or {}
        )
        
        self.security_events.append(event)
        security_logger.log(
            self._severity_to_log_level(severity),
            f"Security Event: {event_type} - {details}"
        )
        
        # Check for patterns
        self._check_security_patterns()
    
    def log_failed_attempt(self, user_id: str, attempt_type: str):
        """Log failed authentication/authorization attempt"""
        if user_id not in self.failed_attempts:
            self.failed_attempts[user_id] = 0
        
        self.failed_attempts[user_id] += 1
        
        if self.failed_attempts[user_id] >= 3:
            self.log_security_event(
                "REPEATED_FAILED_ATTEMPTS",
                SecurityLevel.HIGH,
                user_id,
                {"attempt_type": attempt_type, "count": self.failed_attempts[user_id]}
            )
    
    def _severity_to_log_level(self, severity: SecurityLevel) -> int:
        """Convert security level to logging level"""
        mapping = {
            SecurityLevel.LOW: logging.INFO,
            SecurityLevel.MEDIUM: logging.WARNING,
            SecurityLevel.HIGH: logging.ERROR,
            SecurityLevel.CRITICAL: logging.CRITICAL
        }
        return mapping.get(severity, logging.WARNING)
    
    def _check_security_patterns(self):
        """Check for suspicious patterns in security events"""
        recent_events = [
            event for event in self.security_events
            if event.timestamp > datetime.now() - timedelta(minutes=5)
        ]
        
        if len(recent_events) > 10:
            security_logger.critical("High volume of security events detected")

# Initialize global security components
security_validator = SecurityValidator()
rate_limiter = RateLimiter()
security_monitor = SecurityMonitor()

def secure_transaction_evaluation(func):
    """Decorator for secure transaction evaluation"""
    def wrapper(*args, **kwargs):
        try:
            # Rate limiting check
            user_id = kwargs.get('user_id') or (args[1] if len(args) > 1 else 'unknown')
            
            if not rate_limiter.check_rate_limit(f"user:{user_id}", 50, 60):  # 50 per hour
                raise SecurityViolation("Rate limit exceeded")
            
            # Input validation
            if 'transaction' in kwargs:
                kwargs['transaction'] = security_validator.validate_transaction_data(kwargs['transaction'])
            
            if 'user_history' in kwargs and kwargs['user_history']:
                kwargs['user_history'] = security_validator.validate_user_history(kwargs['user_history'])
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Log successful evaluation
            security_monitor.log_security_event(
                "TRANSACTION_EVALUATED",
                SecurityLevel.LOW,
                user_id,
                {"function": func.__name__, "success": True}
            )
            
            return result
            
        except (ValidationError, SecurityViolation) as e:
            security_monitor.log_security_event(
                "SECURITY_VIOLATION",
                SecurityLevel.HIGH,
                user_id,
                {"error": str(e), "function": func.__name__}
            )
            raise
        
        except Exception as e:
            security_monitor.log_security_event(
                "UNEXPECTED_ERROR",
                SecurityLevel.MEDIUM,
                user_id,
                {"error": str(e), "function": func.__name__}
            )
            raise
    
    return wrapper

print("🛡️ Q-Secure Enhanced Security Utils Loaded")
print("✅ Input validation, rate limiting, and security monitoring ready")
