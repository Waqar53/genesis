"""
GENESIS Security Module
Permission management and audit logging
"""

from .permission_manager import PermissionManager, RiskLevel
from .audit_logger import AuditLogger

__all__ = ['PermissionManager', 'RiskLevel', 'AuditLogger']


class SecurityManager:
    """
    Unified security manager combining permissions and auditing
    """
    
    def __init__(self, config=None):
        self.permissions = PermissionManager(config)
        self.audit = AuditLogger()
        
    def check_and_log(
        self,
        action: str,
        target: str = None,
        context: dict = None
    ) -> tuple:
        """
        Check permission and log the attempt
        
        Returns:
            (allowed, risk_level)
        """
        risk = self.permissions.classify_risk(action, context)
        requires_confirm = self.permissions.requires_confirmation(action, context)
        
        self.audit.log_action(
            action=action,
            target=target,
            result="pending" if requires_confirm else "allowed",
            risk_level=risk.name.lower()
        )
        
        return (not requires_confirm, risk)
        
    def log_confirmation_result(self, action: str, approved: bool, risk_level: str):
        """Log the result of a confirmation request"""
        self.audit.log_confirmation(action, approved, risk_level)
        
    def get_security_status(self) -> dict:
        """Get combined security status"""
        return {
            "permissions": self.permissions.get_status(),
            "audit": self.audit.get_statistics()
        }
