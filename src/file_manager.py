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
    def atomic_write(filepath: str, lines: List[str]):
        """
        Atomically writes a list of lines to a file.

        It writes to a temporary file first, then renames it to the
        final destination to ensure the operation is atomic.

        Args:
            filepath (str): The final path of the file to write.
            lines (List[str]): The lines of content to write to the file.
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
            # Clean up the temp file if it exists
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)
        except Exception as e:
            logger.error(f"An unexpected error occurred during file write: {e}")
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)

