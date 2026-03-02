"""
GENESIS Test Suite
Comprehensive tests for all modules
"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestConfig:
    """Test configuration module"""
    
    def test_config_loads(self):
        """Test that config loads without errors"""
        from src.core.config import Config
        config = Config()
        assert config is not None
        
    def test_config_has_defaults(self):
        """Test that config has default values"""
        from src.core.config import Config
        config = Config()
        
        assert config.voice.wake_word == "jarvis"
        assert config.ai.provider in ["ollama", "groq"]
        assert config.execution.human_like_delays == True
        
    def test_config_validate(self):
        """Test config validation"""
        from src.core.config import Config
        config = Config()
        # Should pass without Groq key if using Ollama
        config.ai.provider = "ollama"
        assert config.validate() == True


class TestHelpers:
    """Test utility helpers"""
    
    def test_human_delay(self):
        """Test human delay function"""
        from src.utils.helpers import human_delay
        import time
        
        start = time.time()
        human_delay(0.1, 0.2)
        elapsed = time.time() - start
        
        assert 0.1 <= elapsed <= 0.3
        
    def test_sanitize_input(self):
        """Test input sanitization"""
        from src.utils.helpers import sanitize_input
        
        # Dangerous characters should be removed
        result = sanitize_input("<script>alert('xss')</script>")
        assert "<" not in result
        assert ">" not in result
        
    def test_retry_decorator(self):
        """Test retry decorator"""
        from src.utils.helpers import retry
        
        call_count = 0
        
        @retry(max_attempts=3, delay=0.1)
        def failing_function():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Fail")
            return "success"
            
        result = failing_function()
        assert result == "success"
        assert call_count == 3


class TestMemory:
    """Test memory systems"""
    
    def test_short_term_memory(self):
        """Test short-term memory"""
        from src.memory.short_term import ShortTermMemory
        
        memory = ShortTermMemory(max_items=10)
        memory.add("Test memory 1", "action")
        memory.add("Test memory 2", "observation")
        
        recent = memory.get_recent(5)
        assert len(recent) == 2
        
    def test_short_term_search(self):
        """Test short-term memory search"""
        from src.memory.short_term import ShortTermMemory
        
        memory = ShortTermMemory()
        memory.add("Opened Chrome browser", "action")
        memory.add("Typed search query", "action")
        
        results = memory.search("Chrome")
        assert len(results) == 1
        assert "Chrome" in results[0]["content"]
        
    def test_context_storage(self):
        """Test context storage"""
        from src.memory.short_term import ShortTermMemory
        
        memory = ShortTermMemory()
        memory.set_context("active_app", "Chrome")
        
        assert memory.get_context_value("active_app") == "Chrome"


class TestSecurity:
    """Test security module"""
    
    def test_risk_classification(self):
        """Test risk level classification"""
        from src.security.permission_manager import PermissionManager, RiskLevel
        
        pm = PermissionManager()
        
        assert pm.classify_risk("open_app") == RiskLevel.LOW
        assert pm.classify_risk("delete_file") == RiskLevel.HIGH
        assert pm.classify_risk("make_payment") == RiskLevel.CRITICAL
        
    def test_confirmation_required(self):
        """Test confirmation requirements"""
        from src.security.permission_manager import PermissionManager
        
        pm = PermissionManager()
        
        assert pm.requires_confirmation("open_app") == False
        assert pm.requires_confirmation("delete_file") == True
        
    def test_whitelist(self):
        """Test whitelisting actions"""
        from src.security.permission_manager import PermissionManager
        
        pm = PermissionManager()
        pm.whitelist_action("delete_file")
        
        assert pm.requires_confirmation("delete_file") == False


class TestAgents:
    """Test agent modules"""
    
    def test_file_agent_init(self):
        """Test file agent initialization"""
        from src.agents.file_agent import FileAgent
        
        agent = FileAgent()
        assert agent.base_path.exists()
        
    def test_file_agent_list_dir(self):
        """Test file agent directory listing"""
        from src.agents.file_agent import FileAgent
        
        agent = FileAgent()
        items = agent.list_directory(".")
        
        assert isinstance(items, list)
        
    def test_app_agent_init(self):
        """Test app agent initialization"""
        from src.agents.app_agent import AppAgent
        
        agent = AppAgent()
        assert agent.system in ["darwin", "windows", "linux"]
        
    def test_system_agent_time(self):
        """Test system agent time function"""
        from src.agents.system_agent import SystemAgent
        
        agent = SystemAgent()
        time = agent.get_current_time()
        
        assert len(time) > 0
        assert "-" in time  # Date format


class TestAIBrain:
    """Test AI Brain (mocked)"""
    
    def test_parse_response_valid_json(self):
        """Test JSON parsing"""
        from src.cognitive.ai_brain import AIBrain
        
        # Mock the constructor
        import unittest.mock as mock
        
        with mock.patch.object(AIBrain, '__init__', lambda x: None):
            brain = AIBrain()
            brain.config = mock.MagicMock()
            
            response = '{"intent": "test", "steps": [], "confidence": 0.9}'
            result = brain._parse_response(response)
            
            assert result["intent"] == "test"
            assert result["confidence"] == 0.9


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
