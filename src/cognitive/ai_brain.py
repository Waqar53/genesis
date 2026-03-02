"""
GENESIS AI Brain
The master AI that understands commands and plans actions
Uses Ollama (local) or Groq (free tier) - 100% FREE!
"""

import json
import time
from typing import Dict, Any, List, Optional
from loguru import logger

# Try to import Ollama
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("ollama not installed - run: pip install ollama")

# Try to import Groq
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("groq not installed - run: pip install groq")


class AIBrain:
    """
    The master AI that understands commands and plans actions
    Uses FREE LLMs: Ollama (local) or Groq (cloud free tier)
    """
    
    # System prompt that defines GENESIS's capabilities
    SYSTEM_PROMPT = """You are GENESIS, an advanced AI assistant with COMPLETE control over the user's computer.

You can:
- Open, close, and control ANY application
- Navigate websites and fill forms
- Send messages (email, messaging apps)
- Manage files and folders
- Edit documents
- Execute system commands
- And literally anything a human can do on a computer

Your task is to understand user commands and break them into executable steps.

RESPONSE FORMAT:
You MUST respond with a valid JSON object containing:
{
  "intent": "what_user_wants",
  "confidence": 0.0-1.0,
  "requires_confirmation": true/false,
  "spoken_response": "what to say to user",
  "agent": "which_agent_to_use",
  "steps": [
    {
      "step": 1,
      "action": "action_type",
      "description": "what this step does",
      "target": "element or target description",
      "value": "value if typing/input needed",
      "wait_after": 1.0
    }
  ]
}

AVAILABLE AGENTS:
- app: Open/close/switch applications
- browser: Web browsing and navigation
- file: File operations
- type: Typing text
- click: Clicking elements
- system: System commands

ACTION TYPES:
- open_app: Open application (target = app name)
- close_app: Close application
- click: Click element (target = description)
- type: Type text (value = text to type)
- press_key: Press key (target = key like "enter", "escape")
- hotkey: Key combination (target = "ctrl+c", "cmd+v")
- navigate: Go to URL (target = url)
- scroll: Scroll (target = "up" or "down")
- wait: Wait (value = seconds)

RULES:
1. Break complex tasks into simple atomic steps
2. Be specific with descriptions for clicking
3. Include wait_after for steps that need loading time
4. Set requires_confirmation=true for dangerous operations (delete, payment, etc)
5. Always include a friendly spoken_response

EXAMPLES:

Command: "Open Chrome"
{
  "intent": "open_application",
  "confidence": 0.95,
  "requires_confirmation": false,
  "spoken_response": "Opening Chrome for you.",
  "agent": "app",
  "steps": [
    {"step": 1, "action": "open_app", "target": "Google Chrome", "wait_after": 2.0}
  ]
}

Command: "Search for weather on Google"
{
  "intent": "web_search",
  "confidence": 0.95,
  "requires_confirmation": false,
  "spoken_response": "Searching for weather on Google.",
  "agent": "browser",
  "steps": [
    {"step": 1, "action": "open_app", "target": "Google Chrome", "wait_after": 2.0},
    {"step": 2, "action": "navigate", "target": "https://www.google.com", "wait_after": 2.0},
    {"step": 3, "action": "click", "target": "search box", "wait_after": 0.5},
    {"step": 4, "action": "type", "value": "weather", "wait_after": 0.5},
    {"step": 5, "action": "press_key", "target": "enter", "wait_after": 2.0}
  ]
}

Now respond to user commands with valid JSON only. No other text."""

    def __init__(self, config=None):
        from src.core.config import config as default_config
        self.config = config or default_config
        
        self.provider = self.config.ai.provider
        self.conversation_history = []
        
        # Initialize clients
        self.ollama_client = None
        self.groq_client = None
        
        if self.provider == "ollama" and OLLAMA_AVAILABLE:
            self.ollama_client = ollama
            logger.info(f"🧠 AI Brain using Ollama ({self.config.ai.ollama_model})")
        elif self.provider == "groq" and GROQ_AVAILABLE:
            if self.config.groq_api_key:
                self.groq_client = Groq(api_key=self.config.groq_api_key)
                logger.info(f"🧠 AI Brain using Groq ({self.config.ai.groq_model})")
            else:
                logger.warning("Groq API key not set, falling back to Ollama")
                self.provider = "ollama"
                
        if not self.ollama_client and not self.groq_client:
            logger.error("No LLM provider available! Install ollama or set GROQ_API_KEY")
            
    def process_command(
        self, 
        user_command: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process user command and generate action plan
        
        Args:
            user_command: What the user said
            context: Current system context
            
        Returns:
            Action plan dictionary
        """
        logger.info(f"🧠 Processing: '{user_command}'")
        
        # Build prompt with context
        prompt = self._build_prompt(user_command, context)
        
        # Get response from LLM
        response_text = self._query_llm(prompt)
        
        # Parse response
        action_plan = self._parse_response(response_text)
        
        # Save to history
        self.conversation_history.append({
            "command": user_command,
            "plan": action_plan,
            "timestamp": time.time()
        })
        
        return action_plan
        
    def _build_prompt(self, command: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Build the prompt for the LLM"""
        prompt = f"User command: \"{command}\"\n\n"
        
        if context:
            prompt += "Current context:\n"
            if context.get("active_window"):
                prompt += f"- Active window: {context['active_window']}\n"
            if context.get("text_content"):
                # Truncate if too long
                text = context['text_content'][:500]
                prompt += f"- Screen text: {text}\n"
                
        prompt += "\nProvide a JSON action plan:"
        return prompt
        
    def _query_llm(self, prompt: str) -> str:
        """Query the LLM (Ollama or Groq)"""
        try:
            if self.provider == "ollama" and self.ollama_client:
                response = self.ollama_client.chat(
                    model=self.config.ai.ollama_model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    options={
                        "temperature": self.config.ai.temperature,
                        "num_predict": self.config.ai.max_tokens
                    }
                )
                return response['message']['content']
                
            elif self.provider == "groq" and self.groq_client:
                response = self.groq_client.chat.completions.create(
                    model=self.config.ai.groq_model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.config.ai.temperature,
                    max_tokens=self.config.ai.max_tokens
                )
                return response.choices[0].message.content
                
        except Exception as e:
            logger.error(f"LLM query failed: {e}")
            return "{}"
            
        return "{}"
        
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse LLM response into structured action plan"""
        try:
            # Try to extract JSON from response
            text = response_text.strip()
            
            # Handle markdown code blocks
            if "```json" in text:
                start = text.find("```json") + 7
                end = text.find("```", start)
                text = text[start:end].strip()
            elif "```" in text:
                start = text.find("```") + 3
                end = text.find("```", start)
                text = text[start:end].strip()
                
            action_plan = json.loads(text)
            
            # Validate required fields
            required = ["intent", "steps"]
            for field in required:
                if field not in action_plan:
                    action_plan[field] = "unknown" if field == "intent" else []
                    
            # Add defaults
            action_plan.setdefault("confidence", 0.8)
            action_plan.setdefault("requires_confirmation", False)
            action_plan.setdefault("spoken_response", "Executing your command.")
            action_plan.setdefault("agent", "general")
            
            logger.info(f"✅ Plan: {action_plan['intent']} ({len(action_plan['steps'])} steps)")
            return action_plan
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error: {e}")
            logger.debug(f"Raw response: {response_text[:500]}")
            
            return {
                "intent": "error",
                "confidence": 0.0,
                "requires_confirmation": False,
                "spoken_response": "Sorry, I had trouble understanding that. Could you try again?",
                "agent": "none",
                "steps": [],
                "error": str(e)
            }
            
    def replan(
        self,
        original_plan: Dict[str, Any],
        current_step: int,
        error: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate new plan when something fails
        
        Args:
            original_plan: The original plan
            current_step: Which step failed
            error: What went wrong
            context: Current screen state
            
        Returns:
            New action plan
        """
        logger.warning(f"🔄 Replanning from step {current_step}: {error}")
        
        prompt = f"""The original plan failed at step {current_step}.

Original intent: {original_plan.get('intent', 'unknown')}
Error: {error}

Original steps:
{json.dumps(original_plan.get('steps', []), indent=2)}

Please generate a NEW plan to accomplish the same goal, accounting for the error.
"""
        
        if context:
            prompt += f"\nCurrent screen shows: {context.get('active_window', 'unknown')}"
            
        response = self._query_llm(prompt)
        return self._parse_response(response)
        
    def simple_response(self, message: str) -> str:
        """Get a simple conversational response"""
        try:
            if self.provider == "ollama" and self.ollama_client:
                response = self.ollama_client.chat(
                    model=self.config.ai.ollama_model,
                    messages=[
                        {"role": "system", "content": "You are GENESIS, a helpful AI assistant. Keep responses brief and friendly."},
                        {"role": "user", "content": message}
                    ]
                )
                return response['message']['content']
                
            elif self.provider == "groq" and self.groq_client:
                response = self.groq_client.chat.completions.create(
                    model=self.config.ai.groq_model,
                    messages=[
                        {"role": "system", "content": "You are GENESIS, a helpful AI assistant. Keep responses brief and friendly."},
                        {"role": "user", "content": message}
                    ]
                )
                return response.choices[0].message.content
                
        except Exception as e:
            logger.error(f"Simple response failed: {e}")
            
        return "I'm here to help!"
