"""
GENESIS Security - Permission Manager
Controls what actions require confirmation
"""

from typing import Dict, Any, List, Set, Optional, Callable
from loguru import logger
from enum import Enum
from datetime import datetime


class RiskLevel(Enum):
    """Risk levels for actions"""
    LOW = 1       # No confirmation needed
    MEDIUM = 2    # May need confirmation based on context
    HIGH = 3      # Always requires confirmation
    CRITICAL = 4  # Requires explicit confirmation + audit


class PermissionManager:
    """
    Permission manager for controlling dangerous operations
    """
    
    # Default dangerous actions that require confirmation
    DEFAULT_HIGH_RISK_ACTIONS = {
        "delete_file",
        "delete_directory", 
        "format_disk",
        "system_command",
        "send_email",
        "send_message",
        "make_payment",
        "share_screen",
        "access_passwords",
        "access_banking",
        "install_software",
        "modify_system",
        "access_camera",
        "access_microphone",
    }
    
    # Critical actions - always require confirmation
    CRITICAL_ACTIONS = {
        "format_disk",
        "delete_all",
        "make_payment",
        "access_passwords",
        "access_banking",
    }
    
    def __init__(self, config=None):
        from src.core.config import config as default_config
        self.config = config or default_config.security
        
        # Actions requiring confirmation
        self.high_risk_actions: Set[str] = set(self.DEFAULT_HIGH_RISK_ACTIONS)
        
        # Add user-configured actions
        if hasattr(self.config, 'require_confirmation'):
            self.high_risk_actions.update(self.config.require_confirmation)
            
        # Whitelisted actions (always allowed)
        self.whitelisted: Set[str] = set()
        
        # Temporary permissions (time-limited)
        self.temp_permissions: Dict[str, datetime] = {}
        
        # Confirmation callback
        self.confirmation_callback: Optional[Callable] = None
        
        logger.info(f"🔒 Permission manager initialized ({len(self.high_risk_actions)} high-risk actions)")
        
    def classify_risk(self, action: str, context: Dict[str, Any] = None) -> RiskLevel:
        """
        Classify the risk level of an action
        
        Args:
            action: Action name
            context: Additional context
            
        Returns:
            Risk level
        """
        action_lower = action.lower()
        
        # Check critical first
        for critical in self.CRITICAL_ACTIONS:
            if critical in action_lower:
                return RiskLevel.CRITICAL
                
        # Check high risk
        for high_risk in self.high_risk_actions:
            if high_risk in action_lower:
                return RiskLevel.HIGH
                
        # Context-based classification
        if context:
            # Large file operations
            if context.get("file_count", 0) > 100:
                return RiskLevel.MEDIUM
            # Operations on important directories
            if any(d in str(context.get("path", "")).lower() 
                   for d in ["/system", "/windows", "documents", "desktop"]):
                return RiskLevel.MEDIUM
                
        return RiskLevel.LOW
        
    def requires_confirmation(self, action: str, context: Dict[str, Any] = None) -> bool:
        """
        Check if action requires user confirmation
        
        Args:
            action: Action name
            context: Additional context
            
        Returns:
            True if confirmation needed
        """
        # Check whitelist
        if action in self.whitelisted:
            return False
            
        # Check temporary permissions
        if action in self.temp_permissions:
            if datetime.now() < self.temp_permissions[action]:
                return False
            else:
                del self.temp_permissions[action]
                
        risk = self.classify_risk(action, context)
        
        return risk.value >= RiskLevel.HIGH.value
        
    async def request_confirmation(
        self,
        action: str,
        description: str,
        details: Dict[str, Any] = None
    ) -> bool:
        """
        Request user confirmation for an action
        
        Args:
            action: Action name
            description: Human-readable description
            details: Additional details
            
        Returns:
            True if user confirms
        """
        risk = self.classify_risk(action, details)
        
        logger.warning(f"⚠️ Confirmation required for: {action}")
        logger.warning(f"   Risk level: {risk.name}")
        logger.warning(f"   Description: {description}")
        
        if self.confirmation_callback:
            return await self.confirmation_callback(action, description, details)
            
        # Default: deny if no callback
        logger.error("No confirmation callback set - denying action")
        return False
        
    def grant_temporary_permission(
        self,
        action: str,
        duration_minutes: int = 5
    ):
        """Grant temporary permission for an action"""
        from datetime import timedelta
        expires = datetime.now() + timedelta(minutes=duration_minutes)
        self.temp_permissions[action] = expires
        logger.info(f"✅ Temporary permission granted: {action} (expires in {duration_minutes}min)")
        
    def whitelist_action(self, action: str):
        """Permanently whitelist an action"""
        self.whitelisted.add(action)
        logger.info(f"✅ Action whitelisted: {action}")
        
    def blacklist_action(self, action: str):
        """Add action to high-risk list"""
        self.high_risk_actions.add(action)
        if action in self.whitelisted:
            self.whitelisted.remove(action)
        logger.info(f"🚫 Action blacklisted: {action}")
        
    def set_confirmation_callback(self, callback: Callable):
        """Set the confirmation callback function"""
        self.confirmation_callback = callback
        
    def get_status(self) -> Dict[str, Any]:
        """Get permission manager status"""
        return {
            "high_risk_count": len(self.high_risk_actions),
            "whitelisted_count": len(self.whitelisted),
            "temp_permissions": len(self.temp_permissions),
            "high_risk_actions": list(self.high_risk_actions)[:10],
        }
