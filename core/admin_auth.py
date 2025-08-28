# Admin Authentication and Session Management
import jwt
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import secrets
import logging

logger = logging.getLogger(__name__)

# JWT Configuration
JWT_SECRET_KEY = "q-secure-admin-secret-key-2024"  # In production, use environment variable
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 8

# Security scheme
security = HTTPBearer()

class AdminAuth:
    """Admin authentication and session management"""
    
    def __init__(self):
        self.active_sessions = {}  # In production, use Redis or database
        
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return self.hash_password(password) == hashed_password
    
    def create_access_token(self, admin_data: Dict[str, Any]) -> str:
        """Create JWT access token for admin"""
        try:
            # Token payload
            payload = {
                "admin_id": admin_data["id"],
                "username": admin_data["username"],
                "role": admin_data["role"],
                "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
                "iat": datetime.utcnow(),
                "type": "access_token"
            }
            
            # Create token
            token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
            
            # Store session
            session_id = secrets.token_urlsafe(32)
            self.active_sessions[session_id] = {
                "admin_id": admin_data["id"],
                "username": admin_data["username"],
                "role": admin_data["role"],
                "created_at": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat(),
                "token": token
            }
            
            logger.info(f"Access token created for admin: {admin_data['username']}")
            return token
            
        except Exception as e:
            logger.error(f"Error creating access token: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not create access token"
            )
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify JWT token and return admin data"""
        try:
            # Decode token
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            
            # Check if token is expired
            if datetime.utcnow() > datetime.fromtimestamp(payload["exp"]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token has expired"
                )
            
            # Update last activity
            self._update_session_activity(payload["admin_id"])
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    
    def logout(self, token: str) -> bool:
        """Logout admin and invalidate session"""
        try:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            admin_id = payload["admin_id"]
            
            # Remove from active sessions
            sessions_to_remove = []
            for session_id, session_data in self.active_sessions.items():
                if session_data["admin_id"] == admin_id:
                    sessions_to_remove.append(session_id)
            
            for session_id in sessions_to_remove:
                del self.active_sessions[session_id]
            
            logger.info(f"Admin logged out: {admin_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error during logout: {e}")
            return False
    
    def _update_session_activity(self, admin_id: str):
        """Update last activity for admin session"""
        for session_data in self.active_sessions.values():
            if session_data["admin_id"] == admin_id:
                session_data["last_activity"] = datetime.now().isoformat()
                break
    
    def get_active_sessions(self) -> Dict[str, Any]:
        """Get all active admin sessions"""
        return self.active_sessions
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        current_time = datetime.now()
        expired_sessions = []
        
        for session_id, session_data in self.active_sessions.items():
            last_activity = datetime.fromisoformat(session_data["last_activity"])
            if current_time - last_activity > timedelta(hours=JWT_EXPIRATION_HOURS):
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.active_sessions[session_id]
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")

# Global admin auth instance
admin_auth = AdminAuth()

# Dependency for protected admin routes
async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """Dependency to get current authenticated admin"""
    try:
        token = credentials.credentials
        admin_data = admin_auth.verify_token(token)
        return admin_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

# Dependency for super admin only routes
async def get_current_super_admin(current_admin: Dict[str, Any] = Depends(get_current_admin)) -> Dict[str, Any]:
    """Dependency to ensure current user is super admin"""
    if current_admin.get("role") != "super_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super admin access required"
        )
    return current_admin

# Role-based access control decorator
def require_role(required_role: str):
    """Decorator to require specific admin role"""
    def role_checker(current_admin: Dict[str, Any] = Depends(get_current_admin)) -> Dict[str, Any]:
        if current_admin.get("role") not in [required_role, "super_admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{required_role}' or higher required"
            )
        return current_admin
    return role_checker

# Admin permission levels
class AdminPermissions:
    SUPER_ADMIN = "super_admin"
    ANALYST = "analyst"
    VIEWER = "viewer"
    
    @staticmethod
    def can_access_system_settings(role: str) -> bool:
        return role == AdminPermissions.SUPER_ADMIN
    
    @staticmethod
    def can_view_all_transactions(role: str) -> bool:
        return role in [AdminPermissions.SUPER_ADMIN, AdminPermissions.ANALYST]
    
    @staticmethod
    def can_modify_risk_thresholds(role: str) -> bool:
        return role == AdminPermissions.SUPER_ADMIN
    
    @staticmethod
    def can_view_quantum_analysis(role: str) -> bool:
        return role in [AdminPermissions.SUPER_ADMIN, AdminPermissions.ANALYST]
