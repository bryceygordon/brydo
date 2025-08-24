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
        self.ghosts_raw = []
        self.no_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}
        self.queries_config = {}
        self.colors_config = {}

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
            self.ghosts_raw = self._extract_section(content, 'ghosts')
            self.no_raw = self._extract_section(content, 'no')
            
            tags_content = self._extract_section(content, 'tags', is_yaml=True)
            aliases_content = self._extract_section(content, 'alias', is_yaml=True)
            constructors_content = self._extract_section(content, 'constructors', is_yaml=True)
            defaults_content = self._extract_section(content, 'default values', is_yaml=True)
            queries_content = self._extract_section(content, 'queries', is_yaml=True)
            colors_content = self._extract_section(content, 'colors', is_yaml=True)

            if tags_content: self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            if aliases_content: self.aliases_config = yaml.safe_load('\n'.join(aliases_content)) or {}
            if constructors_content: self.constructors_config = yaml.safe_load('\n'.join(constructors_content)) or {}
            if defaults_content: self.defaults_config = yaml.safe_load('\n'.join(defaults_content)) or {}
            if queries_content: self.queries_config = yaml.safe_load('\n'.join(queries_content)) or {}
            if colors_content: self.colors_config = yaml.safe_load('\n'.join(colors_content)) or {}
            
            logger.info("Successfully parsed all configuration sections.")

        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML content in {self.filepath}: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while reading {self.filepath}: {e}", exc_info=True)

    def _extract_section(self, content, section_name, is_yaml=False):
        pattern = re.compile(
            rf"###---{re.escape(section_name)}---###\n(.*?)\n###---{re.escape(section_name)} end---###", re.DOTALL
        )
        match = pattern.search(content)
        if not match:
            # For ghosts and queries, it's okay if the section doesn't exist.
            if section_name not in ['ghosts', 'queries']:
                logger.warning(f"Section '{section_name}' not found in the file.")
            return []
        section_content = match.group(1).strip().split('\n')
        if is_yaml:
            return [line for line in section_content if not line.strip().startswith('#')]
        return section_content
