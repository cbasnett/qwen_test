"""MemoryBank module for persistent project context storage."""

import json
import os
import tempfile
import fcntl
from pathlib import Path
from typing import Any, Optional


class MemoryBankError(Exception):
    """Base exception for MemoryBank operations."""
    pass


class FileLockedError(MemoryBankError):
    """Raised when a file is already locked."""
    pass


class FileNotFoundError(MemoryBankError):
    """Raised when a file is not found."""
    pass


class MemoryBank:
    """
    File-based persistence layer for project context storage.
    
    Provides atomic writes and file locking for concurrent access safety.
    """
    
    # Default memory bank directory
    DEFAULT_DIR = "memory-bank"
    
    # Lock file suffix
    LOCK_SUFFIX = ".lock"
    
    # Lock timeout in seconds
    LOCK_TIMEOUT = 30
    
    # Dictionary to track file descriptors for locks
    _lock_fds: dict[Path, int] = {}
    
    def __init__(self, directory: Optional[str] = None):
        """
        Initialize the MemoryBank instance.
        
        Args:
            directory: Path to memory bank directory. Defaults to 'memory-bank'.
        """
        self.directory = Path(directory) if directory else Path(self.DEFAULT_DIR)
        self._ensure_directory()
    
    def _ensure_directory(self) -> None:
        """Ensure the memory bank directory exists."""
        if not self.directory.exists():
            self.directory.mkdir(parents=True, exist_ok=True)
    
    def _get_lock_path(self, file_path: Path) -> Path:
        """Get the lock file path for a given file."""
        return Path(str(file_path) + self.LOCK_SUFFIX)
    
    def _acquire_lock(self, file_path: Path) -> None:
        """
        Acquire an exclusive lock on a file.
        
        Args:
            file_path: Path to the file to lock.
            
        Raises:
            FileLockedError: If the lock cannot be acquired within timeout.
        """
        lock_path = self._get_lock_path(file_path)
        
        # Create lock file if it doesn't exist
        fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR)
        
        # Try to acquire exclusive lock with timeout
        import time
        start_time = time.time()
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except (IOError, OSError):
                if time.time() - start_time >= self.LOCK_TIMEOUT:
                    os.close(fd)
                    raise FileLockedError(f"Could not acquire lock for {file_path}")
                time.sleep(0.1)
        
        # Store file descriptor in class dictionary
        MemoryBank._lock_fds[file_path] = fd
    
    def _release_lock(self, file_path: Path) -> None:
        """
        Release the lock on a file.
        
        Args:
            file_path: Path to the file whose lock to release.
        """
        # Get the file descriptor from our tracking dictionary
        fd = MemoryBank._lock_fds.get(file_path)
        
        if fd is not None:
            # Try to release lock using the file descriptor
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except (IOError, OSError):
                pass
            
            # Close lock file descriptor
            try:
                os.close(fd)
            except (IOError, OSError):
                pass
            
            # Remove from tracking dictionary
            del MemoryBank._lock_fds[file_path]
        
        # Remove lock file
        lock_path = self._get_lock_path(file_path)
        if lock_path.exists():
            try:
                lock_path.unlink()
            except (IOError, OSError):
                pass
    
    def read(self, key: str) -> dict[str, Any]:
        """
        Read a memory bank file.
        
        Args:
            key: The file key (filename without extension).
            
        Returns:
            Dictionary containing the file contents.
            
        Raises:
            FileNotFoundError: If the file doesn't exist.
            MemoryBankError: If reading fails.
        """
        file_path = self.directory / f"{key}.json"
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = json.load(f)
            return content
        except json.JSONDecodeError as e:
            raise MemoryBankError(f"Failed to parse JSON from {file_path}: {e}")
        except (IOError, OSError) as e:
            raise MemoryBankError(f"Failed to read {file_path}: {e}")
    
    def write(self, key: str, data: dict[str, Any]) -> None:
        """
        Write data to a memory bank file atomically.
        
        Args:
            key: The file key (filename without extension).
            data: Dictionary data to write.
            
        Raises:
            MemoryBankError: If writing fails.
        """
        file_path = self.directory / f"{key}.json"
        
        # Acquire lock before writing
        self._acquire_lock(file_path)
        
        try:
            # Write to temporary file first
            fd, temp_path = tempfile.mkstemp(
                dir=self.directory,
                prefix=f"{file_path.name}."
            )
            
            try:
                with os.fdopen(fd, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)
                
                # Atomic rename
                os.replace(temp_path, file_path)
            except Exception:
                # Clean up temp file on error
                try:
                    os.unlink(temp_path)
                except (IOError, OSError):
                    pass
                raise
        finally:
            # Release lock
            self._release_lock(file_path)
    
    def delete(self, key: str) -> None:
        """
        Delete a memory bank file.
        
        Args:
            key: The file key (filename without extension).
            
        Raises:
            FileNotFoundError: If the file doesn't exist.
            MemoryBankError: If deletion fails.
        """
        file_path = self.directory / f"{key}.json"
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            file_path.unlink()
        except (IOError, OSError) as e:
            raise MemoryBankError(f"Failed to delete {file_path}: {e}")
    
    def exists(self, key: str) -> bool:
        """
        Check if a memory bank file exists.
        
        Args:
            key: The file key (filename without extension).
            
        Returns:
            True if the file exists, False otherwise.
        """
        file_path = self.directory / f"{key}.json"
        return file_path.exists()
    
    def list_files(self) -> list[str]:
        """
        List all memory bank files.
        
        Returns:
            List of file keys (without extension).
        """
        files = []
        for file_path in self.directory.glob("*.json"):
            files.append(file_path.stem)
        return sorted(files)
    
    def load_all(self) -> dict[str, dict[str, Any]]:
        """
        Load all memory bank files into a dictionary.
        
        Returns:
            Dictionary mapping keys to their contents.
        """
        result = {}
        for key in self.list_files():
            try:
                result[key] = self.read(key)
            except FileNotFoundError:
                # Skip files that were deleted between listing and reading
                pass
        return result
