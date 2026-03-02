"""
GENESIS File Agent
File system operations: create, read, write, delete, search, organize
"""

import os
import shutil
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger

try:
    import send2trash
    TRASH_AVAILABLE = True
except ImportError:
    TRASH_AVAILABLE = False


class FileAgent:
    """
    File system agent for managing files and folders
    """
    
    def __init__(self, base_path: str = None):
        """
        Initialize file agent
        
        Args:
            base_path: Base directory for operations (default: user home)
        """
        self.base_path = Path(base_path) if base_path else Path.home()
        logger.info(f"📁 File agent initialized (base: {self.base_path})")
        
    def _resolve_path(self, path: str) -> Path:
        """Resolve path relative to base or as absolute"""
        p = Path(path)
        if p.is_absolute():
            return p
        return self.base_path / p
        
    # ==================== READ OPERATIONS ====================
    
    def read_file(self, path: str) -> Optional[str]:
        """
        Read text file contents
        
        Args:
            path: File path
            
        Returns:
            File contents or None
        """
        file_path = self._resolve_path(path)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            logger.info(f"📖 Read: {file_path.name} ({len(content)} chars)")
            return content
        except Exception as e:
            logger.error(f"Failed to read {path}: {e}")
            return None
            
    def list_directory(self, path: str = ".") -> List[Dict[str, Any]]:
        """
        List directory contents
        
        Args:
            path: Directory path
            
        Returns:
            List of file/folder info dicts
        """
        dir_path = self._resolve_path(path)
        
        try:
            items = []
            for item in dir_path.iterdir():
                stat = item.stat()
                items.append({
                    "name": item.name,
                    "path": str(item),
                    "is_dir": item.is_dir(),
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "extension": item.suffix if item.is_file() else None
                })
                
            logger.info(f"📂 Listed: {dir_path.name} ({len(items)} items)")
            return sorted(items, key=lambda x: (not x['is_dir'], x['name']))
            
        except Exception as e:
            logger.error(f"Failed to list {path}: {e}")
            return []
            
    def search_files(
        self, 
        pattern: str, 
        path: str = ".",
        recursive: bool = True,
        max_results: int = 100
    ) -> List[str]:
        """
        Search for files matching pattern
        
        Args:
            pattern: Glob pattern (e.g., "*.py", "report*")
            path: Starting directory
            recursive: Search subdirectories
            max_results: Maximum results to return
            
        Returns:
            List of matching file paths
        """
        search_path = self._resolve_path(path)
        
        try:
            if recursive:
                matches = list(search_path.rglob(pattern))[:max_results]
            else:
                matches = list(search_path.glob(pattern))[:max_results]
                
            results = [str(m) for m in matches]
            logger.info(f"🔍 Found {len(results)} files matching '{pattern}'")
            return results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
            
    def get_file_info(self, path: str) -> Optional[Dict[str, Any]]:
        """Get detailed file information"""
        file_path = self._resolve_path(path)
        
        try:
            stat = file_path.stat()
            return {
                "name": file_path.name,
                "path": str(file_path),
                "size": stat.st_size,
                "size_human": self._format_size(stat.st_size),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "is_dir": file_path.is_dir(),
                "extension": file_path.suffix,
                "parent": str(file_path.parent),
            }
        except Exception as e:
            logger.error(f"Failed to get info for {path}: {e}")
            return None
            
    # ==================== WRITE OPERATIONS ====================
    
    def write_file(self, path: str, content: str, create_dirs: bool = True) -> bool:
        """
        Write content to file
        
        Args:
            path: File path
            content: Content to write
            create_dirs: Create parent directories if needed
            
        Returns:
            True if successful
        """
        file_path = self._resolve_path(path)
        
        try:
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
            logger.info(f"✍️ Written: {file_path.name} ({len(content)} chars)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to write {path}: {e}")
            return False
            
    def append_file(self, path: str, content: str) -> bool:
        """Append content to file"""
        file_path = self._resolve_path(path)
        
        try:
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(content)
            logger.info(f"➕ Appended to: {file_path.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to append to {path}: {e}")
            return False
            
    def create_directory(self, path: str) -> bool:
        """Create a directory (and parents if needed)"""
        dir_path = self._resolve_path(path)
        
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"📁 Created directory: {dir_path.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to create directory {path}: {e}")
            return False
            
    # ==================== MODIFY OPERATIONS ====================
    
    def copy(self, source: str, destination: str) -> bool:
        """Copy file or directory"""
        src = self._resolve_path(source)
        dst = self._resolve_path(destination)
        
        try:
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                
            logger.info(f"📋 Copied: {src.name} → {dst.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to copy: {e}")
            return False
            
    def move(self, source: str, destination: str) -> bool:
        """Move/rename file or directory"""
        src = self._resolve_path(source)
        dst = self._resolve_path(destination)
        
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            logger.info(f"📦 Moved: {src.name} → {dst.name}")
            return True
        except Exception as e:
            logger.error(f"Failed to move: {e}")
            return False
            
    def rename(self, path: str, new_name: str) -> bool:
        """Rename file or directory"""
        file_path = self._resolve_path(path)
        new_path = file_path.parent / new_name
        return self.move(str(file_path), str(new_path))
        
    # ==================== DELETE OPERATIONS ====================
    
    def delete(self, path: str, to_trash: bool = True) -> bool:
        """
        Delete file or directory
        
        Args:
            path: Path to delete
            to_trash: Move to trash instead of permanent delete
            
        Returns:
            True if successful
        """
        file_path = self._resolve_path(path)
        
        try:
            if to_trash and TRASH_AVAILABLE:
                send2trash.send2trash(str(file_path))
                logger.info(f"🗑️ Moved to trash: {file_path.name}")
            else:
                if file_path.is_dir():
                    shutil.rmtree(file_path)
                else:
                    file_path.unlink()
                logger.warning(f"❌ Permanently deleted: {file_path.name}")
                
            return True
        except Exception as e:
            logger.error(f"Failed to delete {path}: {e}")
            return False
            
    # ==================== UTILITY METHODS ====================
    
    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} PB"
        
    def get_disk_usage(self, path: str = ".") -> Dict[str, Any]:
        """Get disk usage statistics"""
        dir_path = self._resolve_path(path)
        
        try:
            total, used, free = shutil.disk_usage(dir_path)
            return {
                "total": self._format_size(total),
                "used": self._format_size(used),
                "free": self._format_size(free),
                "percent_used": round(used / total * 100, 1)
            }
        except Exception as e:
            logger.error(f"Failed to get disk usage: {e}")
            return {}
            
    def find_duplicates(self, path: str = ".", by_name: bool = True) -> List[List[str]]:
        """Find duplicate files by name or content"""
        search_path = self._resolve_path(path)
        
        from collections import defaultdict
        
        if by_name:
            # Group by filename
            groups = defaultdict(list)
            for file in search_path.rglob("*"):
                if file.is_file():
                    groups[file.name].append(str(file))
                    
            return [files for files in groups.values() if len(files) > 1]
        else:
            # Group by file hash (content)
            import hashlib
            groups = defaultdict(list)
            
            for file in search_path.rglob("*"):
                if file.is_file() and file.stat().st_size < 100_000_000:  # < 100MB
                    try:
                        hash_md5 = hashlib.md5()
                        with open(file, "rb") as f:
                            for chunk in iter(lambda: f.read(4096), b""):
                                hash_md5.update(chunk)
                        groups[hash_md5.hexdigest()].append(str(file))
                    except:
                        pass
                        
            return [files for files in groups.values() if len(files) > 1]
