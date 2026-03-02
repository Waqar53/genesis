"""
GENESIS Long-Term Memory
Persistent memory using ChromaDB for vector similarity search
"""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.warning("chromadb not available - run: pip install chromadb")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers not available")


class LongTermMemory:
    """
    Long-term persistent memory using ChromaDB
    Stores memories with vector embeddings for semantic search
    """
    
    def __init__(
        self,
        persist_directory: str = "./data/memory",
        embedding_model: str = "all-MiniLM-L6-v2"
    ):
        """
        Initialize long-term memory
        
        Args:
            persist_directory: Where to store the database
            embedding_model: Sentence transformer model for embeddings
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        self.client = None
        self.collection = None
        self.embedder = None
        
        self._initialize()
        
    def _initialize(self):
        """Initialize ChromaDB and embedding model"""
        if not CHROMADB_AVAILABLE:
            logger.error("ChromaDB not available. Memory disabled.")
            return
            
        try:
            # Initialize ChromaDB
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory)
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="genesis_memories",
                metadata={"description": "GENESIS long-term memory storage"}
            )
            
            logger.info(f"📚 Long-term memory initialized ({self.collection.count()} items)")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            
        # Load embedding model
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("📚 Embedding model loaded")
            except Exception as e:
                logger.warning(f"Failed to load embedding model: {e}")
                
    def _get_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text"""
        if self.embedder:
            try:
                embedding = self.embedder.encode(text)
                return embedding.tolist()
            except Exception as e:
                logger.error(f"Embedding failed: {e}")
        return None
        
    def store(
        self,
        content: str,
        memory_type: str = "general",
        metadata: Dict[str, Any] = None,
        importance: int = 5
    ) -> bool:
        """
        Store a memory
        
        Args:
            content: Memory content
            memory_type: Category (action, fact, preference, etc.)
            metadata: Additional data
            importance: 1-10 importance score
            
        Returns:
            True if stored successfully
        """
        if not self.collection:
            return False
            
        try:
            # Generate ID
            memory_id = f"{memory_type}_{datetime.now().timestamp()}"
            
            # Prepare metadata
            meta = {
                "type": memory_type,
                "importance": importance,
                "timestamp": datetime.now().isoformat(),
                **(metadata or {})
            }
            # ChromaDB requires simple types in metadata
            meta = {k: str(v) if not isinstance(v, (str, int, float, bool)) else v 
                    for k, v in meta.items()}
            
            # Store with or without custom embedding
            embedding = self._get_embedding(content)
            
            if embedding:
                self.collection.add(
                    documents=[content],
                    embeddings=[embedding],
                    metadatas=[meta],
                    ids=[memory_id]
                )
            else:
                self.collection.add(
                    documents=[content],
                    metadatas=[meta],
                    ids=[memory_id]
                )
                
            logger.debug(f"💾 Stored memory: {content[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store memory: {e}")
            return False
            
    def recall(
        self,
        query: str,
        n_results: int = 5,
        memory_type: str = None,
        min_importance: int = None
    ) -> List[Dict[str, Any]]:
        """
        Recall relevant memories using semantic search
        
        Args:
            query: What to search for
            n_results: Maximum results
            memory_type: Filter by type
            min_importance: Minimum importance score
            
        Returns:
            List of relevant memories
        """
        if not self.collection:
            return []
            
        try:
            # Build where filter
            where_filter = {}
            if memory_type:
                where_filter["type"] = memory_type
            if min_importance:
                where_filter["importance"] = {"$gte": min_importance}
                
            # Query with embedding if available
            query_embedding = self._get_embedding(query)
            
            if query_embedding:
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results,
                    where=where_filter if where_filter else None
                )
            else:
                # Fallback to text search
                results = self.collection.query(
                    query_texts=[query],
                    n_results=n_results,
                    where=where_filter if where_filter else None
                )
                
            # Format results
            memories = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    memories.append({
                        "content": doc,
                        "id": results['ids'][0][i] if results['ids'] else None,
                        "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                        "distance": results['distances'][0][i] if results.get('distances') else None
                    })
                    
            logger.debug(f"🔍 Recalled {len(memories)} memories for: {query[:30]}...")
            return memories
            
        except Exception as e:
            logger.error(f"Recall failed: {e}")
            return []
            
    def get_all(
        self,
        memory_type: str = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get all memories (with optional filter)"""
        if not self.collection:
            return []
            
        try:
            where_filter = {"type": memory_type} if memory_type else None
            
            results = self.collection.get(
                where=where_filter,
                limit=limit
            )
            
            memories = []
            for i, doc in enumerate(results['documents']):
                memories.append({
                    "content": doc,
                    "id": results['ids'][i],
                    "metadata": results['metadatas'][i]
                })
                
            return memories
            
        except Exception as e:
            logger.error(f"Get all failed: {e}")
            return []
            
    def delete(self, memory_id: str) -> bool:
        """Delete a specific memory"""
        if not self.collection:
            return False
            
        try:
            self.collection.delete(ids=[memory_id])
            logger.debug(f"🗑️ Deleted memory: {memory_id}")
            return True
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            return False
            
    def count(self) -> int:
        """Get total number of memories"""
        if not self.collection:
            return 0
        return self.collection.count()
        
    def clear_all(self) -> bool:
        """Clear all memories"""
        if not self.client:
            return False
            
        try:
            self.client.delete_collection("genesis_memories")
            self.collection = self.client.create_collection(
                name="genesis_memories",
                metadata={"description": "GENESIS long-term memory storage"}
            )
            logger.warning("🗑️ All memories cleared!")
            return True
        except Exception as e:
            logger.error(f"Clear failed: {e}")
            return False


class UserPreferences(LongTermMemory):
    """
    Specialized memory for user preferences
    Learns and remembers user patterns
    """
    
    PREFERENCE_TYPES = [
        "app_preference",    # Preferred apps for tasks
        "time_preference",   # When user does things
        "style_preference",  # How user likes things done
        "shortcut",          # User-defined shortcuts
        "correction"         # When user corrects the AI
    ]
    
    def __init__(self, persist_directory: str = "./data/preferences"):
        super().__init__(persist_directory)
        
    def learn_preference(
        self,
        preference_type: str,
        key: str,
        value: str,
        context: str = ""
    ) -> bool:
        """
        Learn a new user preference
        
        Args:
            preference_type: Type of preference
            key: What the preference is about
            value: The preference value
            context: When this applies
        """
        content = f"{key}: {value}"
        
        return self.store(
            content=content,
            memory_type=preference_type,
            metadata={
                "key": key,
                "value": value,
                "context": context
            },
            importance=7
        )
        
    def get_preference(
        self,
        key: str,
        default: str = None
    ) -> Optional[str]:
        """Get a stored preference"""
        results = self.recall(key, n_results=1)
        
        if results:
            return results[0].get("metadata", {}).get("value", default)
        return default
        
    def get_preferences_for_context(self, context: str) -> List[Dict[str, Any]]:
        """Get all preferences relevant to a context"""
        return self.recall(context, n_results=10)
