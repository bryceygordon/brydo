# src/file_manager.py
"""
Handles safe reading and writing of files.
"""
import os
import logging
from typing import List

logger = logging.getLogger(__name__)

class FileManager:
    """
    Manages atomic file writing to prevent data corruption.
    """
    @staticmethod
    def atomic_write_raw(filepath: str, lines: List[str]):
        """
        Atomically writes a list of lines to a file, preserving them as-is.
        This is for writing back a file that has been read with readlines().
        """
        temp_filepath = f"{filepath}.tmp"
        try:
            with open(temp_filepath, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            os.rename(temp_filepath, filepath)
            logger.info(f"Successfully wrote to {filepath}")
        except IOError as e:
            logger.error(f"Failed to write to file {filepath}: {e}")
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)

    @staticmethod
    def atomic_write(filepath: str, lines: List[str]):
        """
        Atomically writes a list of lines, adding a newline to each.
        This is for writing freshly composed lines.
        """
        temp_filepath = f"{filepath}.tmp"
        try:
            with open(temp_filepath, 'w', encoding='utf-8') as f:
                for line in lines:
                    f.write(f"{line}\n")
            
            os.rename(temp_filepath, filepath)
            logger.info(f"Successfully wrote to {filepath}")
        except IOError as e:
            logger.error(f"Failed to write to file {filepath}: {e}")
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)
