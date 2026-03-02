"""
GENESIS System Agent
System-level operations: clipboard, system info, commands
"""

import os
import platform
import subprocess
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class SystemAgent:
    """
    System-level operations agent
    Handles clipboard, system info, and safe commands
    """
    
    def __init__(self):
        self.system = platform.system()
        self.is_macos = self.system == "Darwin"
        self.is_windows = self.system == "Windows"
        self.is_linux = self.system == "Linux"
        
        logger.info(f"🖥️ System agent initialized ({self.system})")
        
    # ==================== CLIPBOARD ====================
    
    def get_clipboard(self) -> str:
        """Get clipboard content"""
        try:
            if self.is_macos:
                result = subprocess.run(
                    ["pbpaste"],
                    capture_output=True,
                    text=True
                )
                return result.stdout
                
            elif self.is_windows:
                import win32clipboard
                win32clipboard.OpenClipboard()
                try:
                    data = win32clipboard.GetClipboardData()
                    return data
                finally:
                    win32clipboard.CloseClipboard()
                    
            elif self.is_linux:
                result = subprocess.run(
                    ["xclip", "-selection", "clipboard", "-o"],
                    capture_output=True,
                    text=True
                )
                return result.stdout
                
        except Exception as e:
            logger.error(f"Failed to get clipboard: {e}")
            return ""
            
    def set_clipboard(self, text: str) -> bool:
        """Set clipboard content"""
        try:
            if self.is_macos:
                process = subprocess.Popen(
                    ["pbcopy"],
                    stdin=subprocess.PIPE
                )
                process.communicate(text.encode('utf-8'))
                
            elif self.is_windows:
                import win32clipboard
                win32clipboard.OpenClipboard()
                try:
                    win32clipboard.EmptyClipboard()
                    win32clipboard.SetClipboardText(text)
                finally:
                    win32clipboard.CloseClipboard()
                    
            elif self.is_linux:
                process = subprocess.Popen(
                    ["xclip", "-selection", "clipboard"],
                    stdin=subprocess.PIPE
                )
                process.communicate(text.encode('utf-8'))
                
            logger.info(f"📋 Copied to clipboard: {text[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set clipboard: {e}")
            return False
            
    # ==================== SYSTEM INFO ====================
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information"""
        info = {
            "os": self.system,
            "os_version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "hostname": platform.node(),
        }
        
        if PSUTIL_AVAILABLE:
            # CPU
            info["cpu_count"] = psutil.cpu_count()
            info["cpu_percent"] = psutil.cpu_percent(interval=1)
            
            # Memory
            mem = psutil.virtual_memory()
            info["memory_total"] = self._format_bytes(mem.total)
            info["memory_available"] = self._format_bytes(mem.available)
            info["memory_percent"] = mem.percent
            
            # Disk
            disk = psutil.disk_usage('/')
            info["disk_total"] = self._format_bytes(disk.total)
            info["disk_free"] = self._format_bytes(disk.free)
            info["disk_percent"] = disk.percent
            
            # Battery (if available)
            try:
                battery = psutil.sensors_battery()
                if battery:
                    info["battery_percent"] = battery.percent
                    info["battery_plugged"] = battery.power_plugged
            except:
                pass
                
        return info
        
    def get_cpu_usage(self) -> float:
        """Get current CPU usage percentage"""
        if PSUTIL_AVAILABLE:
            return psutil.cpu_percent(interval=1)
        return 0.0
        
    def get_memory_usage(self) -> Dict[str, Any]:
        """Get memory usage details"""
        if PSUTIL_AVAILABLE:
            mem = psutil.virtual_memory()
            return {
                "total": self._format_bytes(mem.total),
                "available": self._format_bytes(mem.available),
                "used": self._format_bytes(mem.used),
                "percent": mem.percent
            }
        return {}
        
    def get_battery_status(self) -> Optional[Dict[str, Any]]:
        """Get battery status"""
        if not PSUTIL_AVAILABLE:
            return None
            
        try:
            battery = psutil.sensors_battery()
            if battery:
                return {
                    "percent": battery.percent,
                    "plugged": battery.power_plugged,
                    "time_left": str(battery.secsleft // 60) + " min" if battery.secsleft > 0 else "unknown"
                }
        except:
            pass
        return None
        
    # ==================== COMMANDS ====================
    
    def run_safe_command(self, command: str) -> Dict[str, Any]:
        """
        Run a safe system command
        
        Only allows whitelisted commands for safety
        """
        # Whitelist of safe commands
        safe_commands = [
            "date", "whoami", "hostname", "pwd", "echo",
            "ls", "dir", "cal", "uptime"
        ]
        
        # Check if command starts with a safe command
        cmd_base = command.split()[0] if command else ""
        
        if cmd_base not in safe_commands:
            logger.warning(f"⚠️ Blocked unsafe command: {command}")
            return {
                "success": False,
                "error": f"Command '{cmd_base}' not in whitelist. For safety, only these commands are allowed: {safe_commands}"
            }
            
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Command timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    # ==================== VOLUME & BRIGHTNESS ====================
    
    def set_volume(self, level: int) -> bool:
        """Set system volume (0-100)"""
        level = max(0, min(100, level))
        
        try:
            if self.is_macos:
                subprocess.run([
                    "osascript", "-e",
                    f"set volume output volume {level}"
                ])
                
            elif self.is_windows:
                # Requires nircmd or similar
                # This is a simple approach using pycaw
                try:
                    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                    from comtypes import CLSCTX_ALL
                    
                    devices = AudioUtilities.GetSpeakers()
                    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    volume = interface.QueryInterface(IAudioEndpointVolume)
                    volume.SetMasterVolumeLevelScalar(level / 100.0, None)
                except:
                    pass
                    
            elif self.is_linux:
                subprocess.run(["amixer", "set", "Master", f"{level}%"])
                
            logger.info(f"🔊 Volume set to: {level}%")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set volume: {e}")
            return False
            
    def mute(self, muted: bool = True) -> bool:
        """Mute or unmute system audio"""
        try:
            if self.is_macos:
                cmd = "with output muted" if muted else "without output muted"
                subprocess.run(["osascript", "-e", f"set volume {cmd}"])
                
            elif self.is_linux:
                cmd = "mute" if muted else "unmute"
                subprocess.run(["amixer", "set", "Master", cmd])
                
            logger.info(f"🔇 Audio {'muted' if muted else 'unmuted'}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to mute: {e}")
            return False
            
    # ==================== UTILITIES ====================
    
    def _format_bytes(self, bytes_val: int) -> str:
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024:
                return f"{bytes_val:.1f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.1f} PB"
        
    def get_current_time(self) -> str:
        """Get current date and time"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    def get_uptime(self) -> str:
        """Get system uptime"""
        if PSUTIL_AVAILABLE:
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            
            days = uptime.days
            hours, remainder = divmod(uptime.seconds, 3600)
            minutes = remainder // 60
            
            return f"{days}d {hours}h {minutes}m"
        return "unknown"
