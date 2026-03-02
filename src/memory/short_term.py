"""
GENESIS Short-Term Memory
Maintains context of recent interactions and actions
"""

from collections import deque
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger


class ShortTermMemory:
    """
    Short-term memory for maintaining conversation context
    Uses a fixed-size sliding window
    """
    
    def __init__(self, max_items: int = 50):
        """
        Initialize short-term memory
        
        Args:
            max_items: Maximum items to remember
        """
        self.max_items = max_items
        self.memories: deque = deque(maxlen=max_items)
        self.context: Dict[str, Any] = {}  # Current context
        
        logger.info(f"🧠 Short-term memory initialized (max: {max_items})")
        
    def add(
        self,
        content: str,
        memory_type: str = "action",
        metadata: Dict[str, Any] = None
    ):
        """
        Add a memory
        
        Args:
            content: What to remember
            memory_type: Type (action, response, observation, etc.)
            metadata: Additional data
        """
        memory = {
            "content": content,
            "type": memory_type,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.memories.append(memory)
        logger.debug(f"📝 Remembered: {content[:50]}...")
        
    def get_recent(self, n: int = 10, memory_type: str = None) -> List[Dict[str, Any]]:
        """
        Get recent memories
        
        Args:
            n: Number of memories to return
            memory_type: Filter by type
            
        Returns:
            List of recent memories
        """
        memories = list(self.memories)
        
        if memory_type:
            memories = [m for m in memories if m["type"] == memory_type]
            
        return memories[-n:]
        
    def get_context(self) -> Dict[str, Any]:
        """Get current context including recent memories"""
        return {
            "current": self.context,
            "recent_actions": self.get_recent(5, "action"),
            "recent_observations": self.get_recent(3, "observation"),
            "memory_count": len(self.memories)
        }
        
    def set_context(self, key: str, value: Any):
        """Set a context value"""
        self.context[key] = value
        logger.debug(f"📌 Context set: {key}")
        
    def get_context_value(self, key: str, default: Any = None) -> Any:
        """Get a context value"""
        return self.context.get(key, default)
        
    def clear_context(self):
        """Clear current context"""
        self.context = {}
        
    def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Simple text search in memories
        
        Args:
            query: Search query
            limit: Max results
            
        Returns:
            Matching memories
        """
        query_lower = query.lower()
        matches = []
        
        for memory in reversed(self.memories):
            if query_lower in memory["content"].lower():
                matches.append(memory)
                if len(matches) >= limit:
                    break
                    
        return matches
        
    def get_summary(self) -> str:
        """Get a text summary of recent memories"""
        recent = self.get_recent(10)
        
        if not recent:
            return "No recent memories."
            
        lines = []
        for mem in recent:
            timestamp = mem["timestamp"].split("T")[1].split(".")[0]
            lines.append(f"[{timestamp}] {mem['type']}: {mem['content'][:100]}")
            
        return "\n".join(lines)
        
    def clear(self):
        """Clear all memories"""
        self.memories.clear()
        self.context = {}
        logger.info("🧹 Short-term memory cleared")
