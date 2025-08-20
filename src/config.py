# src/config.py
"""
Handles the loading and parsing of the todo.txt file, including all configuration sections.
"""
import logging
import os
import re
import yaml

# Initialize logger
logger = logging.getLogger(__name__)

class Config:
    """
    Manages the application configuration by parsing the todo.txt file.
    """
    def __init__(self, filepath='todo.txt'):
        """
        Initializes the Config object.

        Args:
            filepath (str): The path to the todo.txt file.
        """
        self.filepath = filepath
        self.tasks_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}

        if not os.path.exists(self.filepath):
            logger.error(f"Configuration file not found at: {self.filepath}")
            raise FileNotFoundError(f"todo.txt not found at the specified path: {self.filepath}")

        self._load_and_parse_file()

    def _load_and_parse_file(self):
        """
        Loads the content of the todo.txt file and parses it into sections.
        """
        logger.info(f"Loading and parsing configuration from: {self.filepath}")
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            self.tasks_raw = self._extract_section(content, 'todo')
            
            tags_content = self._extract_section(content, 'tags', is_yaml=True)
            aliases_content = self._extract_section(content, 'alias', is_yaml=True)
            constructors_content = self._extract_section(content, 'constructers', is_yaml=True)
            defaults_content = self._extract_section(content, 'default values', is_yaml=True)

            if tags_content:
                self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            if aliases_content:
                self.aliases_config = yaml.safe_load('\n'.join(aliases_content)) or {}
            if constructors_content:
                self.constructors_config = yaml.safe_load('\n'.join(constructors_content)) or {}
            if defaults_content:
                self.defaults_config = yaml.safe_load('\n'.join(defaults_content)) or {}
            
            logger.info("Successfully parsed all configuration sections.")

        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML content in {self.filepath}: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while reading {self.filepath}: {e}")

    def _extract_section(self, content, section_name, is_yaml=False):
        """
        Extracts a specific section from the raw file content.

        Args:
            content (str): The full content of the todo.txt file.
            section_name (str): The name of the section to extract (e.g., 'todo', 'tags').
            is_yaml (bool): If True, removes initial comment lines from the section.

        Returns:
            list: A list of strings, where each string is a line from the section.
        """
        pattern = re.compile(
            rf"###---{re.escape(section_name)}---###\n(.*?)\n###---{re.escape(section_name)} end---###",
            re.DOTALL
        )
        match = pattern.search(content)
        if not match:
            logger.warning(f"Section '{section_name}' not found in the file.")
            return []

        section_content = match.group(1).strip().split('\n')
        
        if is_yaml:
            # For YAML sections, filter out comment lines at the start
            return [line for line in section_content if not line.strip().startswith('#')]
            
        return section_content
