"""
GENESIS Memory Module
Short-term and long-term memory systems
"""

from .short_term import ShortTermMemory
from .long_term import LongTermMemory, UserPreferences

__all__ = ['ShortTermMemory', 'LongTermMemory', 'UserPreferences']


class MemoryManager:
    """
    Unified memory manager combining short and long-term memory
    """
    
    def __init__(
        self,
        memory_path: str = "./data/memory",
        max_short_term: int = 50
    ):
        self.short_term = ShortTermMemory(max_items=max_short_term)
        self.long_term = LongTermMemory(persist_directory=memory_path)
        self.preferences = UserPreferences(persist_directory=f"{memory_path}/preferences")
        
    def remember(
        self,
        content: str,
        memory_type: str = "action",
        persist: bool = False,
        importance: int = 5
    ):
        """
        Remember something
        
        Args:
            content: What to remember
            memory_type: Type of memory
            persist: Store in long-term memory too
            importance: 1-10 importance score
        """
        # Always add to short-term
        self.short_term.add(content, memory_type)
        
        # Optionally persist
        if persist or importance >= 7:
            self.long_term.store(content, memory_type, importance=importance)
            
    def recall(
        self,
        query: str,
        include_long_term: bool = True
    ):
        """
        Recall relevant memories
        
        Args:
            query: What to search for
            include_long_term: Search long-term memory too
        """
        results = {
            "short_term": self.short_term.search(query),
            "context": self.short_term.get_context()
        }
        
        if include_long_term:
            results["long_term"] = self.long_term.recall(query)
            results["preferences"] = self.preferences.get_preferences_for_context(query)
            
        return results
        
    def get_full_context(self):
        """Get comprehensive context for AI"""
        return {
            "recent_memories": self.short_term.get_summary(),
            "current_context": self.short_term.context,
            "memory_counts": {
                "short_term": len(self.short_term.memories),
                "long_term": self.long_term.count(),
                "preferences": self.preferences.count()
            }
        }
