"""
GENESIS Universal Controller
Human-like mouse and keyboard control
"""

import time
import random
import platform
import subprocess
from typing import Tuple, Optional, List
from loguru import logger

try:
    import pyautogui
    pyautogui.FAILSAFE = True  # Move mouse to corner to abort
    pyautogui.PAUSE = 0.1
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    logger.warning("pyautogui not available")


class UniversalController:
    """
    Universal controller for mouse and keyboard
    Executes actions in a human-like manner
    """
    
    def __init__(self, config=None):
        from src.core.config import config as default_config
        self.config = config or default_config.execution
        
        self.system = platform.system().lower()
        
        if PYAUTOGUI_AVAILABLE:
            self.screen_width, self.screen_height = pyautogui.size()
            logger.info(f"🖱️ Controller initialized ({self.screen_width}x{self.screen_height})")
        else:
            self.screen_width, self.screen_height = 1920, 1080
            logger.warning("Running in limited mode without pyautogui")
            
    def _human_delay(self):
        """Add human-like delay between actions"""
        if self.config.human_like_delays:
            delay = random.uniform(self.config.min_delay, self.config.max_delay)
            time.sleep(delay)
            
    def click(
        self, 
        x: int, 
        y: int, 
        button: str = 'left',
        clicks: int = 1
    ):
        """
        Click at coordinates
        
        Args:
            x, y: Coordinates
            button: 'left', 'right', or 'middle'
            clicks: Number of clicks
        """
        if not PYAUTOGUI_AVAILABLE:
            logger.error("pyautogui not available")
            return
            
        logger.info(f"🖱️ Clicking at ({x}, {y})")
        
        # Move with human-like curve
        self._move_to(x, y)
        
        # Add small random offset (humans don't click exact pixels)
        offset_x = x + random.randint(-2, 2)
        offset_y = y + random.randint(-2, 2)
        
        pyautogui.click(offset_x, offset_y, clicks=clicks, button=button)
        self._human_delay()
        
    def _move_to(self, x: int, y: int):
        """Move mouse with human-like bezier curve"""
        if not PYAUTOGUI_AVAILABLE:
            return
            
        start_x, start_y = pyautogui.position()
        
        # Simple curve simulation
        steps = random.randint(10, 20)
        
        for i in range(steps):
            progress = (i + 1) / steps
            
            # Ease-out curve
            progress = 1 - (1 - progress) ** 2
            
            current_x = start_x + (x - start_x) * progress
            current_y = start_y + (y - start_y) * progress
            
            # Add slight noise
            current_x += random.uniform(-2, 2)
            current_y += random.uniform(-2, 2)
            
            pyautogui.moveTo(int(current_x), int(current_y))
            time.sleep(0.01)
            
    def type_text(self, text: str, interval: float = None):
        """
        Type text with human-like variations
        
        Args:
            text: Text to type
            interval: Delay between keystrokes
        """
        if not PYAUTOGUI_AVAILABLE:
            logger.error("pyautogui not available")
            return
            
        logger.info(f"⌨️ Typing: '{text[:30]}{'...' if len(text) > 30 else ''}'")
        
        for char in text:
            # Variable typing speed
            if interval:
                delay = interval
            elif char.isalnum():
                delay = random.uniform(0.03, 0.1)
            else:
                delay = random.uniform(0.08, 0.15)
                
            pyautogui.write(char, interval=0)
            time.sleep(delay)
            
        self._human_delay()
        
    def press_key(self, key: str):
        """
        Press a single key
        
        Args:
            key: Key name (enter, escape, tab, etc.)
        """
        if not PYAUTOGUI_AVAILABLE:
            return
            
        logger.debug(f"⌨️ Pressing: {key}")
        pyautogui.press(key)
        self._human_delay()
        
    def hotkey(self, *keys):
        """
        Press keyboard shortcut
        
        Args:
            keys: Keys to press together (e.g., 'ctrl', 'c')
        """
        if not PYAUTOGUI_AVAILABLE:
            return
            
        logger.debug(f"⌨️ Hotkey: {' + '.join(keys)}")
        pyautogui.hotkey(*keys)
        self._human_delay()
        
    def scroll(self, amount: int, direction: str = 'down'):
        """
        Scroll the screen
        
        Args:
            amount: Number of scroll clicks
            direction: 'up' or 'down'
        """
        if not PYAUTOGUI_AVAILABLE:
            return
            
        scroll_amount = -amount if direction == 'down' else amount
        logger.debug(f"📜 Scrolling {direction} {amount}")
        pyautogui.scroll(scroll_amount)
        self._human_delay()
        
    def open_app(self, app_name: str) -> bool:
        """
        Open an application
        
        Args:
            app_name: Name of the application
            
        Returns:
            True if successful
        """
        logger.info(f"🚀 Opening: {app_name}")
        
        try:
            if self.system == "darwin":  # macOS
                # Try using 'open' command
                subprocess.Popen(["open", "-a", app_name])
                return True
                
            elif self.system == "windows":
                # Try Start menu search approach
                if PYAUTOGUI_AVAILABLE:
                    pyautogui.press('win')
                    time.sleep(0.5)
                    pyautogui.write(app_name, interval=0.05)
                    time.sleep(0.5)
                    pyautogui.press('enter')
                    return True
                    
            elif self.system == "linux":
                # Try common launchers
                subprocess.Popen([app_name.lower()])
                return True
                
        except Exception as e:
            logger.error(f"Failed to open {app_name}: {e}")
            
            # Fallback: try searching
            if PYAUTOGUI_AVAILABLE:
                try:
                    if self.system == "darwin":
                        # Spotlight search
                        pyautogui.hotkey('command', 'space')
                        time.sleep(0.3)
                        pyautogui.write(app_name, interval=0.05)
                        time.sleep(0.5)
                        pyautogui.press('enter')
                        return True
                except:
                    pass
                    
        return False
        
    def close_app(self, app_name: str = None) -> bool:
        """
        Close an application (current if none specified)
        
        Args:
            app_name: Name of app to close, or None for current
            
        Returns:
            True if successful
        """
        logger.info(f"❌ Closing: {app_name or 'current app'}")
        
        try:
            if self.system == "darwin":
                self.hotkey('command', 'q')
                return True
            elif self.system == "windows":
                self.hotkey('alt', 'F4')
                return True
            elif self.system == "linux":
                self.hotkey('alt', 'F4')
                return True
                
        except Exception as e:
            logger.error(f"Failed to close app: {e}")
            
        return False
        
    def navigate_to_url(self, url: str) -> bool:
        """
        Navigate to URL in browser
        
        Args:
            url: URL to navigate to
            
        Returns:
            True if successful
        """
        logger.info(f"🌐 Navigating to: {url}")
        
        try:
            if PYAUTOGUI_AVAILABLE:
                # Open address bar
                if self.system == "darwin":
                    self.hotkey('command', 'l')
                else:
                    self.hotkey('ctrl', 'l')
                    
                time.sleep(0.3)
                
                # Clear and type URL
                self.hotkey('command' if self.system == "darwin" else 'ctrl', 'a')
                time.sleep(0.1)
                self.type_text(url)
                time.sleep(0.2)
                self.press_key('enter')
                
                return True
                
        except Exception as e:
            logger.error(f"Navigation failed: {e}")
            
        return False
        
    def execute_step(self, step: dict) -> bool:
        """
        Execute a single action step
        
        Args:
            step: Step dictionary from action plan
            
        Returns:
            True if successful
        """
        action = step.get("action", "")
        target = step.get("target", "")
        value = step.get("value", "")
        wait_after = step.get("wait_after", 0.5)
        
        logger.info(f"▶️ Step {step.get('step', '?')}: {action} - {step.get('description', '')}")
        
        try:
            if action == "open_app":
                success = self.open_app(target)
                
            elif action == "close_app":
                success = self.close_app(target if target else None)
                
            elif action == "click":
                # Need vision system to find element
                from src.perception.vision_system import VisionSystem
                vision = VisionSystem()
                coords = vision.find_element_by_text(target)
                if coords:
                    self.click(coords[0], coords[1])
                    success = True
                else:
                    logger.warning(f"Could not find: {target}")
                    success = False
                    
            elif action == "type":
                self.type_text(value)
                success = True
                
            elif action == "press_key":
                self.press_key(target)
                success = True
                
            elif action == "hotkey":
                keys = target.replace('+', ' ').split()
                # Replace common aliases
                keys = ['command' if k == 'cmd' else k for k in keys]
                self.hotkey(*keys)
                success = True
                
            elif action == "navigate":
                success = self.navigate_to_url(target)
                
            elif action == "scroll":
                direction = target if target in ['up', 'down'] else 'down'
                amount = int(value) if value else 3
                self.scroll(amount, direction)
                success = True
                
            elif action == "wait":
                wait_time = float(value) if value else 1.0
                time.sleep(wait_time)
                success = True
                
            else:
                logger.warning(f"Unknown action: {action}")
                success = False
                
            # Wait after action
            if wait_after > 0:
                time.sleep(wait_after)
                
            return success
            
        except Exception as e:
            logger.error(f"Step execution failed: {e}")
            return False
            
    def screenshot(self) -> Optional[any]:
        """Take a screenshot"""
        if not PYAUTOGUI_AVAILABLE:
            return None
            
        return pyautogui.screenshot()
