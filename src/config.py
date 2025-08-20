# src/config.py
"""
Handles the loading and parsing of the todo.txt file, including all configuration sections.
"""
import logging
import os
import re
import yaml

logger = logging.getLogger(__name__)

class Config:
    """
    Manages the application configuration by parsing the todo.txt file.
    """
    def __init__(self, filepath='todo.txt'):
        self.filepath = filepath
        self.tasks_raw = []
        self.ghosts_raw = [] # NEW: For recurring task templates
        self.tags_config = {}
        # ... (rest of attributes are the same)
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}

        if not os.path.exists(self.filepath):
            logger.error(f"Configuration file not found at: {self.filepath}")
            raise FileNotFoundError(f"todo.txt not found: {self.filepath}")
        self._load_and_parse_file()

    def _load_and_parse_file(self):
        logger.info(f"Loading and parsing configuration from: {self.filepath}")
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            self.tasks_raw = self._extract_section(content, 'todo')
            self.ghosts_raw = self._extract_section(content, 'ghosts') # NEW

            # ... (rest of the parsing is the same)
            tags_content = self._extract_section(content, 'tags', is_yaml=True)
            if tags_content: self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            # ... (other sections)
            logger.info("Successfully parsed all configuration sections.")
        except Exception as e:
            logger.error(f"An error occurred while reading {self.filepath}: {e}", exc_info=True)

    def _extract_section(self, content, section_name, is_yaml=False):
        # ... (this function remains the same)
        pattern = re.compile(
            rf"###---{re.escape(section_name)}---###\n(.*?)\n###---{re.escape(section_name)} end---###", re.DOTALL
        )
        match = pattern.search(content)
        if not match:
            logger.warning(f"Section '{section_name}' not found in the file.")
            return []
        section_content = match.group(1).strip().split('\n')
        if is_yaml:
            return [line for line in section_content if not line.strip().startswith('#')]
        return section_content
