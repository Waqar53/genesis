"""
GENESIS Agents Module
Task-specific agents for browser, files, apps, documents, messaging, and system
"""

from .browser_agent import BrowserAgent, BrowserAgentSync
from .file_agent import FileAgent
from .app_agent import AppAgent
from .document_agent import DocumentAgent
from .messaging_agent import EmailAgent, NotificationAgent
from .system_agent import SystemAgent

__all__ = [
    'BrowserAgent',
    'BrowserAgentSync',
    'FileAgent',
    'AppAgent',
    'DocumentAgent',
    'EmailAgent',
    'NotificationAgent',
    'SystemAgent'
]


class AgentRegistry:
    """
    Registry for all available agents
    """
    
    def __init__(self):
        self._agents = {}
        
    def register(self, name: str, agent):
        """Register an agent"""
        self._agents[name] = agent
        
    def get(self, name: str):
        """Get an agent by name"""
        return self._agents.get(name)
        
    def list_agents(self):
        """List all registered agents"""
        return list(self._agents.keys())
        
    def initialize_all(self):
        """Initialize all default agents"""
        self.register("browser", BrowserAgentSync())
        self.register("file", FileAgent())
        self.register("app", AppAgent())
        self.register("document", DocumentAgent())
        self.register("notification", NotificationAgent())
        self.register("system", SystemAgent())
        
        return self
