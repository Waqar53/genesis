"""
GENESIS App Agent
Application control: launch, close, switch, list running apps
"""

import os
import time
import platform
import subprocess
from typing import List, Optional, Dict, Any
from loguru import logger

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    logger.warning("psutil not available")


class AppAgent:
    """
    Application control agent
    Handles launching, closing, and switching applications
    """
    
    def __init__(self):
        self.system = platform.system().lower()
        self.is_macos = self.system == "darwin"
        self.is_windows = self.system == "windows"
        self.is_linux = self.system == "linux"
        
        logger.info(f"🖥️ App agent initialized ({self.system})")
        
    def open_app(self, app_name: str) -> bool:
        """
        Open an application
        
        Args:
            app_name: Name of application to open
            
        Returns:
            True if successful
        """
        logger.info(f"🚀 Opening: {app_name}")
        
        try:
            if self.is_macos:
                return self._open_app_macos(app_name)
            elif self.is_windows:
                return self._open_app_windows(app_name)
            elif self.is_linux:
                return self._open_app_linux(app_name)
            return False
            
        except Exception as e:
            logger.error(f"Failed to open {app_name}: {e}")
            return False
            
    def _open_app_macos(self, app_name: str) -> bool:
        """Open app on macOS"""
        # Common app name mappings
        app_aliases = {
            "chrome": "Google Chrome",
            "firefox": "Firefox",
            "safari": "Safari",
            "terminal": "Terminal",
            "finder": "Finder",
            "notes": "Notes",
            "calendar": "Calendar",
            "mail": "Mail",
            "messages": "Messages",
            "music": "Music",
            "photos": "Photos",
            "settings": "System Preferences",
            "vscode": "Visual Studio Code",
            "code": "Visual Studio Code",
            "slack": "Slack",
            "discord": "Discord",
            "spotify": "Spotify",
            "word": "Microsoft Word",
            "excel": "Microsoft Excel",
            "powerpoint": "Microsoft PowerPoint",
        }
        
        # Normalize app name
        app_lower = app_name.lower()
        actual_name = app_aliases.get(app_lower, app_name)
        
        # Try to open
        result = subprocess.run(
            ["open", "-a", actual_name],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logger.info(f"✅ Opened: {actual_name}")
            return True
            
        # Try Spotlight search as fallback
        try:
            subprocess.run(["osascript", "-e", f'''
                tell application "System Events"
                    keystroke space using command down
                    delay 0.3
                    keystroke "{app_name}"
                    delay 0.5
                    keystroke return
                end tell
            '''], capture_output=True)
            return True
        except:
            pass
            
        return False
        
    def _open_app_windows(self, app_name: str) -> bool:
        """Open app on Windows"""
        app_aliases = {
            "chrome": "chrome",
            "firefox": "firefox",
            "edge": "msedge",
            "notepad": "notepad",
            "calculator": "calc",
            "explorer": "explorer",
            "cmd": "cmd",
            "powershell": "powershell",
            "vscode": "code",
            "word": "winword",
            "excel": "excel",
            "powerpoint": "powerpnt",
        }
        
        app_lower = app_name.lower()
        cmd = app_aliases.get(app_lower, app_name)
        
        try:
            subprocess.Popen(cmd, shell=True)
            logger.info(f"✅ Opened: {app_name}")
            return True
        except:
            # Try Start menu search
            try:
                import pyautogui
                pyautogui.press('win')
                time.sleep(0.5)
                pyautogui.write(app_name, interval=0.05)
                time.sleep(0.5)
                pyautogui.press('enter')
                return True
            except:
                pass
                
        return False
        
    def _open_app_linux(self, app_name: str) -> bool:
        """Open app on Linux"""
        app_aliases = {
            "chrome": "google-chrome",
            "firefox": "firefox",
            "terminal": "gnome-terminal",
            "files": "nautilus",
            "vscode": "code",
        }
        
        app_lower = app_name.lower()
        cmd = app_aliases.get(app_lower, app_name.lower())
        
        try:
            subprocess.Popen([cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.info(f"✅ Opened: {app_name}")
            return True
        except:
            pass
            
        return False
        
    def close_app(self, app_name: str = None, force: bool = False) -> bool:
        """
        Close an application
        
        Args:
            app_name: App to close (None = active app)
            force: Force kill if graceful close fails
            
        Returns:
            True if successful
        """
        logger.info(f"❌ Closing: {app_name or 'active app'}")
        
        try:
            if app_name and PSUTIL_AVAILABLE:
                # Find and close by name
                for proc in psutil.process_iter(['name', 'pid']):
                    if app_name.lower() in proc.info['name'].lower():
                        if force:
                            proc.kill()
                        else:
                            proc.terminate()
                        logger.info(f"✅ Closed: {proc.info['name']}")
                        return True
                        
            # Close active window
            if self.is_macos:
                subprocess.run(["osascript", "-e", 'tell application "System Events" to keystroke "q" using command down'])
            elif self.is_windows:
                import pyautogui
                pyautogui.hotkey('alt', 'F4')
            elif self.is_linux:
                import pyautogui
                pyautogui.hotkey('alt', 'F4')
                
            return True
            
        except Exception as e:
            logger.error(f"Failed to close app: {e}")
            return False
            
    def switch_to_app(self, app_name: str) -> bool:
        """
        Switch to (bring to front) an application
        
        Args:
            app_name: Name of app to switch to
            
        Returns:
            True if successful
        """
        logger.info(f"🔄 Switching to: {app_name}")
        
        try:
            if self.is_macos:
                subprocess.run(["osascript", "-e", f'tell application "{app_name}" to activate'])
                return True
            elif self.is_windows:
                # Use pyautogui Alt+Tab simulation
                import pyautogui
                # This is a simple approach; more sophisticated would use win32gui
                pyautogui.hotkey('alt', 'tab')
                return True
            elif self.is_linux:
                subprocess.run(["wmctrl", "-a", app_name])
                return True
                
        except Exception as e:
            logger.error(f"Failed to switch to {app_name}: {e}")
            
        return False
        
    def list_running_apps(self) -> List[Dict[str, Any]]:
        """
        List all running applications
        
        Returns:
            List of running apps with details
        """
        if not PSUTIL_AVAILABLE:
            return []
            
        apps = []
        seen_names = set()
        
        try:
            for proc in psutil.process_iter(['name', 'pid', 'cpu_percent', 'memory_percent']):
                try:
                    info = proc.info
                    name = info['name']
                    
                    # Skip duplicates and system processes
                    if name in seen_names or name.startswith('_'):
                        continue
                        
                    seen_names.add(name)
                    apps.append({
                        "name": name,
                        "pid": info['pid'],
                        "cpu": round(info['cpu_percent'] or 0, 1),
                        "memory": round(info['memory_percent'] or 0, 1)
                    })
                    
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
            # Sort by memory usage
            apps.sort(key=lambda x: x['memory'], reverse=True)
            
            logger.debug(f"Found {len(apps)} running apps")
            return apps[:50]  # Return top 50
            
        except Exception as e:
            logger.error(f"Failed to list apps: {e}")
            return []
            
    def is_app_running(self, app_name: str) -> bool:
        """Check if an application is running"""
        if not PSUTIL_AVAILABLE:
            return False
            
        try:
            for proc in psutil.process_iter(['name']):
                if app_name.lower() in proc.info['name'].lower():
                    return True
        except:
            pass
            
        return False
        
    def get_active_window(self) -> Optional[str]:
        """Get the name of the currently active window"""
        try:
            if self.is_macos:
                result = subprocess.run(
                    ["osascript", "-e", '''
                        tell application "System Events"
                            set frontApp to name of first application process whose frontmost is true
                        end tell
                        return frontApp
                    '''],
                    capture_output=True,
                    text=True
                )
                return result.stdout.strip()
                
            elif self.is_windows:
                import win32gui
                window = win32gui.GetForegroundWindow()
                return win32gui.GetWindowText(window)
                
            elif self.is_linux:
                result = subprocess.run(
                    ["xdotool", "getactivewindow", "getwindowname"],
                    capture_output=True,
                    text=True
                )
                return result.stdout.strip()
                
        except Exception as e:
            logger.warning(f"Could not get active window: {e}")
            
        return None
        
    def minimize_all(self) -> bool:
        """Minimize all windows (show desktop)"""
        try:
            if self.is_macos:
                # Mission Control gesture or F11
                subprocess.run(["osascript", "-e", '''
                    tell application "Finder"
                        set visible of every process to false
                        set visible of process "Finder" to true
                    end tell
                '''])
            elif self.is_windows:
                import pyautogui
                pyautogui.hotkey('win', 'd')
            elif self.is_linux:
                subprocess.run(["wmctrl", "-k", "on"])
                
            logger.info("📉 Minimized all windows")
            return True
        except Exception as e:
            logger.error(f"Failed to minimize: {e}")
            return False
