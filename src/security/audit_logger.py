"""
GENESIS Security - Audit Logger
Logs all actions for security and debugging
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger


class AuditLogger:
    """
    Audit logger for tracking all GENESIS actions
    """
    
    def __init__(self, log_dir: str = "./logs/audit"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_log_file = self._get_log_file()
        self.session_id = self._generate_session_id()
        
        logger.info(f"📋 Audit logger initialized (session: {self.session_id[:8]}...)")
        
        # Log session start
        self.log_event("session_start", {"session_id": self.session_id})
        
    def _get_log_file(self) -> Path:
        """Get current day's log file"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        return self.log_dir / f"audit_{date_str}.jsonl"
        
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        import uuid
        return str(uuid.uuid4())
        
    def log_event(
        self,
        event_type: str,
        data: Dict[str, Any],
        success: bool = True,
        risk_level: str = "low"
    ):
        """
        Log an audit event
        
        Args:
            event_type: Type of event (command, action, confirmation, etc.)
            data: Event data
            success: Whether event was successful
            risk_level: Risk level of the action
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self.session_id,
            "event_type": event_type,
            "success": success,
            "risk_level": risk_level,
            "data": data
        }
        
        try:
            # Rotate log file if day changed
            if self.current_log_file.name != self._get_log_file().name:
                self.current_log_file = self._get_log_file()
                
            with open(self.current_log_file, 'a') as f:
                f.write(json.dumps(entry) + '\n')
                
        except Exception as e:
            logger.error(f"Audit log write failed: {e}")
            
    def log_command(
        self,
        command: str,
        intent: str,
        confidence: float,
        agent: str = None
    ):
        """Log a user command"""
        self.log_event("command", {
            "command": command,
            "intent": intent,
            "confidence": confidence,
            "agent": agent
        })
        
    def log_action(
        self,
        action: str,
        target: str = None,
        result: str = None,
        success: bool = True,
        risk_level: str = "low"
    ):
        """Log an executed action"""
        self.log_event("action", {
            "action": action,
            "target": target,
            "result": result
        }, success=success, risk_level=risk_level)
        
    def log_confirmation(
        self,
        action: str,
        approved: bool,
        risk_level: str
    ):
        """Log a confirmation request and response"""
        self.log_event("confirmation", {
            "action": action,
            "approved": approved
        }, risk_level=risk_level)
        
    def log_error(
        self,
        error_type: str,
        message: str,
        stack_trace: str = None
    ):
        """Log an error"""
        self.log_event("error", {
            "error_type": error_type,
            "message": message,
            "stack_trace": stack_trace
        }, success=False, risk_level="medium")
        
    def get_session_events(self) -> list:
        """Get all events from current session"""
        events = []
        
        try:
            if self.current_log_file.exists():
                with open(self.current_log_file, 'r') as f:
                    for line in f:
                        try:
                            event = json.loads(line.strip())
                            if event.get("session_id") == self.session_id:
                                events.append(event)
                        except json.JSONDecodeError:
                            pass
        except Exception as e:
            logger.error(f"Failed to read session events: {e}")
            
        return events
        
    def get_recent_events(self, count: int = 50) -> list:
        """Get recent events across all sessions"""
        events = []
        
        try:
            if self.current_log_file.exists():
                with open(self.current_log_file, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-count:]:
                        try:
                            events.append(json.loads(line.strip()))
                        except json.JSONDecodeError:
                            pass
        except Exception as e:
            logger.error(f"Failed to read recent events: {e}")
            
        return events
        
    def get_high_risk_events(self, days: int = 7) -> list:
        """Get high-risk events from recent logs"""
        from datetime import timedelta
        
        high_risk_events = []
        cutoff = datetime.now() - timedelta(days=days)
        
        try:
            for log_file in sorted(self.log_dir.glob("audit_*.jsonl"))[-days:]:
                with open(log_file, 'r') as f:
                    for line in f:
                        try:
                            event = json.loads(line.strip())
                            if event.get("risk_level") in ["high", "critical"]:
                                event_time = datetime.fromisoformat(event["timestamp"])
                                if event_time >= cutoff:
                                    high_risk_events.append(event)
                        except:
                            pass
        except Exception as e:
            logger.error(f"Failed to get high-risk events: {e}")
            
        return high_risk_events
        
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit statistics for current session"""
        events = self.get_session_events()
        
        stats = {
            "total_events": len(events),
            "commands": sum(1 for e in events if e["event_type"] == "command"),
            "actions": sum(1 for e in events if e["event_type"] == "action"),
            "errors": sum(1 for e in events if e["event_type"] == "error"),
            "confirmations": sum(1 for e in events if e["event_type"] == "confirmation"),
            "success_rate": 0.0
        }
        
        successful = sum(1 for e in events if e.get("success", True))
        if events:
            stats["success_rate"] = round(successful / len(events) * 100, 1)
            
        return stats
