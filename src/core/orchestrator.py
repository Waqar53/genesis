"""
GENESIS - Full Orchestrator
Coordinates ALL components: voice, vision, AI, agents, memory, security
"""

import time
from typing import Optional, Dict, Any
from loguru import logger


class Orchestrator:
    """
    Master orchestrator that ties ALL GENESIS systems together
    """
    
    def __init__(self):
        from src.core.config import config
        
        logger.info("🚀 Initializing GENESIS (Full System)...")
        
        self.config = config
        
        # Initialize ALL components
        logger.info("📦 Loading core systems...")
        
        # Perception Layer
        from src.perception.voice_interface import VoiceInterface
        from src.perception.vision_system import VisionSystem
        self.voice = VoiceInterface()
        self.vision = VisionSystem()
        
        # Cognitive Layer
        from src.cognitive.ai_brain import AIBrain
        self.brain = AIBrain()
        
        # Execution Layer
        from src.execution.controller import UniversalController
        self.controller = UniversalController()
        
        # Agents Layer
        logger.info("🤖 Loading agents...")
        from src.agents import AgentRegistry
        self.agents = AgentRegistry().initialize_all()
        
        # Memory Layer
        logger.info("🧠 Loading memory systems...")
        from src.memory import MemoryManager
        self.memory = MemoryManager(
            memory_path=self.config.memory.memory_path,
            max_short_term=self.config.memory.max_short_term
        )
        
        # Security Layer
        logger.info("🔒 Loading security systems...")
        from src.security import SecurityManager
        self.security = SecurityManager(self.config)
        
        # Set up confirmation callback
        self.security.permissions.set_confirmation_callback(self._confirm_action)
        
        self.is_running = False
        
        logger.info("✅ GENESIS fully initialized!")
        self._print_status()
        
    def _print_status(self):
        """Print system status"""
        print("\n" + "="*50)
        print("🌟 GENESIS SYSTEM STATUS")
        print("="*50)
        print(f"🎤 Voice:    Ready (wake word: '{self.config.voice.wake_word}')")
        print(f"👁️ Vision:   Ready")
        print(f"🧠 AI Brain: {self.config.ai.provider.upper()}")
        print(f"🤖 Agents:   {len(self.agents.list_agents())} loaded")
        print(f"📚 Memory:   {self.memory.long_term.count()} long-term memories")
        print(f"🔒 Security: Active")
        print("="*50 + "\n")
        
    async def _confirm_action(
        self, 
        action: str, 
        description: str, 
        details: Dict[str, Any]
    ) -> bool:
        """Confirmation callback for security system"""
        self.voice.speak(f"Should I proceed with {description}?")
        
        response = self.voice.get_command(timeout=5)
        
        if response and any(word in response.lower() for word in ["yes", "yeah", "proceed", "confirm", "do it"]):
            self.security.log_confirmation_result(action, True, "high")
            return True
            
        self.security.log_confirmation_result(action, False, "high")
        return False
        
    def start(self):
        """Start the main listening loop"""
        self.is_running = True
        self.voice.speak("Genesis is fully online. All systems ready. Say Jarvis to wake me up.")
        
        logger.info("🎧 Starting main loop...")
        
        while self.is_running:
            try:
                if self.voice.listen_for_wake_word(timeout=None):
                    self._handle_interaction()
                    
            except KeyboardInterrupt:
                logger.info("Shutdown requested...")
                break
            except Exception as e:
                logger.error(f"Main loop error: {e}")
                self.security.audit.log_error("main_loop", str(e))
                time.sleep(1)
                
        self.stop()
        
    def _handle_interaction(self):
        """Handle a complete interaction cycle"""
        # Acknowledge
        self.voice.speak("Yes?")
        
        # Get command
        command = self.voice.get_command(timeout=10)
        
        if not command:
            self.voice.speak("Sorry, I didn't catch that.")
            return
            
        logger.info(f"📝 Command: {command}")
        
        # Remember command
        self.memory.remember(f"User said: {command}", "command", persist=True)
        
        # Get context
        context = self._get_full_context()
        
        # Process with AI
        plan = self.brain.process_command(command, context)
        
        # Log command
        self.security.audit.log_command(
            command=command,
            intent=plan.get("intent", "unknown"),
            confidence=plan.get("confidence", 0),
            agent=plan.get("agent")
        )
        
        # Check security for each step
        if plan.get("requires_confirmation"):
            allowed, risk = self.security.check_and_log(
                plan.get("intent", "unknown_action"),
                context={"command": command}
            )
            
            if not allowed:
                self.voice.speak(f"This requires confirmation. {plan.get('spoken_response', 'Should I proceed?')}")
                confirm = self.voice.get_command(timeout=5)
                
                if not confirm or "yes" not in confirm.lower():
                    self.voice.speak("Cancelled.")
                    self.memory.remember(f"Cancelled: {command}", "action")
                    return
                    
        # Speak response
        if plan.get("spoken_response"):
            self.voice.speak(plan["spoken_response"])
            
        # Execute
        self._execute_plan(plan)
        
        # Remember result
        self.memory.remember(
            f"Executed: {plan.get('intent', 'task')} ({len(plan.get('steps', []))} steps)",
            "action",
            persist=True
        )
        
    def _get_full_context(self) -> Dict[str, Any]:
        """Get comprehensive context for AI"""
        vision_context = self.vision.get_context()
        memory_context = self.memory.get_full_context()
        
        return {
            **vision_context,
            **memory_context,
            "available_agents": self.agents.list_agents()
        }
        
    def _execute_plan(self, plan: Dict[str, Any]):
        """Execute an action plan using appropriate agents"""
        steps = plan.get("steps", [])
        agent_name = plan.get("agent", "general")
        
        if not steps:
            logger.warning("No steps to execute")
            return
            
        logger.info(f"▶️ Executing {len(steps)} steps with agent: {agent_name}")
        
        for step in steps:
            try:
                action = step.get("action", "")
                
                # Log action
                self.security.audit.log_action(
                    action=action,
                    target=step.get("target"),
                    risk_level=self.security.permissions.classify_risk(action).name.lower()
                )
                
                # Route to appropriate agent or controller
                success = self._execute_step(step, agent_name)
                
                if not success:
                    logger.warning(f"Step failed, attempting recovery...")
                    context = self.vision.get_context()
                    new_plan = self.brain.replan(plan, step.get('step', 0), "Step failed", context)
                    
                    if new_plan.get("steps"):
                        self._execute_plan(new_plan)
                    else:
                        self.voice.speak("I encountered an issue and couldn't complete the task.")
                    return
                    
            except Exception as e:
                logger.error(f"Execution error: {e}")
                self.security.audit.log_error("execution", str(e))
                self.voice.speak("Sorry, something went wrong.")
                return
                
        logger.info("✅ All steps executed successfully!")
        
    def _execute_step(self, step: dict, agent_name: str) -> bool:
        """Execute a single step using the right agent"""
        action = step.get("action", "")
        target = step.get("target", "")
        value = step.get("value", "")
        
        # Get the appropriate agent
        if agent_name == "browser" or action == "navigate":
            agent = self.agents.get("browser")
            if agent:
                if action == "navigate":
                    return agent.navigate(target)
                elif action == "search":
                    return agent.search_google(value or target)
                    
        elif agent_name == "app" or action in ["open_app", "close_app"]:
            agent = self.agents.get("app")
            if agent:
                if action == "open_app":
                    return agent.open_app(target)
                elif action == "close_app":
                    return agent.close_app(target)
                    
        elif agent_name == "file" or "file" in action:
            agent = self.agents.get("file")
            if agent:
                if action == "read_file":
                    content = agent.read_file(target)
                    return content is not None
                elif action == "list_files":
                    items = agent.list_directory(target or ".")
                    return len(items) >= 0
                    
        # Default: use universal controller
        return self.controller.execute_step(step)
        
    def process_single_command(self, command: str) -> Dict[str, Any]:
        """Process a single command programmatically"""
        context = self._get_full_context()
        plan = self.brain.process_command(command, context)
        
        if plan.get("steps"):
            self._execute_plan(plan)
            
        return plan
        
    def get_status(self) -> Dict[str, Any]:
        """Get full system status"""
        return {
            "running": self.is_running,
            "agents": self.agents.list_agents(),
            "memory": {
                "short_term": len(self.memory.short_term.memories),
                "long_term": self.memory.long_term.count()
            },
            "security": self.security.get_security_status()
        }
        
    def stop(self):
        """Stop the orchestrator"""
        self.is_running = False
        self.voice.stop_listening()
        
        # Final audit entry
        self.security.audit.log_event("session_end", {
            "stats": self.security.audit.get_statistics()
        })
        
        self.voice.speak("Goodbye!")
        logger.info("🛑 GENESIS stopped")
