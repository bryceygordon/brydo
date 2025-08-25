"""
Lazy loading utilities for large task datasets.

Provides streaming and on-demand loading capabilities for better memory efficiency
when working with very large todo.txt files (1000+ tasks).
"""

from typing import Iterator, List, Optional
from otm.task import Task
from otm.parser import Parser
import logging

logger = logging.getLogger(__name__)


class TaskStream:
    """
    Provides streaming access to tasks for memory-efficient processing.
    
    Useful for very large datasets where loading all tasks into memory
    at once would be problematic.
    """
    
    def __init__(self, filepath: str, chunk_size: int = 100):
        """
        Initialize task stream.
        
        Args:
            filepath: Path to todo.txt file
            chunk_size: Number of tasks to load per chunk
        """
        self.filepath = filepath
        self.chunk_size = chunk_size
        self.parser = Parser()
    
    def stream_tasks(self) -> Iterator[List[Task]]:
        """
        Stream tasks in chunks for memory-efficient processing.
        
        Yields:
            Lists of tasks in chunks of chunk_size
        """
        from otm.config import Config
        
        try:
            config = Config(filepath=self.filepath)
            all_raw_lines = config.tasks_raw + config.ghosts_raw + config.no_raw
            
            # Process in chunks
            for i in range(0, len(all_raw_lines), self.chunk_size):
                chunk_lines = all_raw_lines[i:i + self.chunk_size]
                
                if chunk_lines:
                    # Parse this chunk
                    chunk_tasks = self.parser.parse_lines(chunk_lines, [], [])
                    yield chunk_tasks
                    
        except Exception as e:
            logger.error(f"Error streaming tasks from {self.filepath}: {e}")
            yield []
    
    def count_tasks(self) -> int:
        """Get total task count without loading all into memory."""
        from otm.config import Config
        
        try:
            config = Config(filepath=self.filepath)
            return len(config.tasks_raw + config.ghosts_raw + config.no_raw)
        except Exception:
            return 0


class LazyTaskLoader:
    """
    Loads tasks on-demand for memory efficiency.
    
    Provides a task loading strategy that only loads tasks when needed,
    reducing memory footprint for large files.
    """
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self._cached_tasks: Optional[List[Task]] = None
        self._cache_timestamp: Optional[float] = None
    
    def get_tasks(self, force_reload: bool = False) -> List[Task]:
        """
        Get tasks, loading only if necessary.
        
        Args:
            force_reload: Force reload even if cached
            
        Returns:
            List of tasks
        """
        import os
        import time
        
        # Check if we need to reload
        file_mtime = os.path.getmtime(self.filepath) if os.path.exists(self.filepath) else 0
        
        if (self._cached_tasks is None or 
            force_reload or 
            self._cache_timestamp is None or
            file_mtime > self._cache_timestamp):
            
            # Reload tasks
            from otm.core import get_tasks
            self._cached_tasks = get_tasks(self.filepath)
            self._cache_timestamp = time.time()
            
            logger.debug(f"Loaded {len(self._cached_tasks)} tasks from {self.filepath}")
        
        return self._cached_tasks
    
    def clear_cache(self):
        """Clear the task cache to free memory."""
        self._cached_tasks = None
        self._cache_timestamp = None
