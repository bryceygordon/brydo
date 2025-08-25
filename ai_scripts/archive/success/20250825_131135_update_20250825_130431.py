#!/usr/bin/env python3
"""
Update pyproject.toml for proper system-wide installation with pipx
"""

def main():
    """Update pyproject.toml with proper metadata and dependencies."""
    
    pyproject_content = """[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "brydo"
version = "1.0.0"
description = "A powerful, feature-rich todo.txt-based task management system with advanced capabilities"
readme = "README.md"
requires-python = ">=3.8"
license = {text = "MIT"}
authors = [
    {name = "Brydo Development Team", email = "dev@brydo.org"},
]
maintainers = [
    {name = "Brydo Development Team", email = "dev@brydo.org"},
]
keywords = [
    "todo",
    "task-management", 
    "productivity",
    "todo.txt",
    "cli",
    "project-management",
    "recurring-tasks",
    "query-engine"
]
classifiers = [
    "Development Status :: 5 - Production/Stable",
    "Intended Audience :: End Users/Desktop",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Topic :: Office/Business",
    "Topic :: Utilities",
    "Topic :: Software Development :: Libraries :: Python Modules",
    "Environment :: Console",
]
dependencies = [
    "PyYAML>=6.0.1",
    "click>=8.1.7", 
    "python-dateutil>=2.8.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-mock>=3.0.0",
    "psutil>=5.8.0",  # For performance monitoring
]
performance = [
    "psutil>=5.8.0",  # For performance monitoring and benchmarks
]
all = [
    "pytest>=7.0.0",
    "pytest-mock>=3.0.0", 
    "psutil>=5.8.0",
]

[project.urls]
Homepage = "https://github.com/brydo/brydo"
Documentation = "https://github.com/brydo/brydo/blob/main/DOCS.md"
Repository = "https://github.com/brydo/brydo.git"
"Bug Tracker" = "https://github.com/brydo/brydo/issues"
Changelog = "https://github.com/brydo/brydo/blob/main/CHANGELOG.md"

[project.scripts]
bd = "otm.cli:main"
brydo = "otm.cli:main"

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
include = ["otm*"]

[tool.setuptools.package-data]
"*" = ["*.md", "*.txt", "*.yaml", "*.yml"]

# Testing configuration
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = [
    "--strict-markers",
    "--strict-config", 
    "--verbose",
]
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
    "performance: marks tests as performance tests",
    "integration: marks tests as integration tests",
]

# Coverage configuration (if using pytest-cov)
[tool.coverage.run]
source = ["src"]
omit = [
    "*/tests/*",
    "*/test_*.py",
    "*/__pycache__/*",
]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError",
    "raise NotImplementedError",
]

# Code formatting with black (if using)
[tool.black]
line-length = 88
target-version = ['py38']
include = '\\.pyi?$'
extend-exclude = '''
/(
  # directories
  \\.eggs
  | \\.git
  | \\.mypy_cache
  | \\.tox
  | \\.venv
  | build
  | dist
)/
'''

# Import sorting with isort (if using)
[tool.isort]
profile = "black"
line_length = 88
multi_line_output = 3
include_trailing_comma = true
force_grid_wrap = 0
combine_as_imports = true
"""

    # Create backup of existing file
    import os
    import shutil
    from datetime import datetime
    
    if os.path.exists("pyproject.toml"):
        backup_path = f"pyproject.toml.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2("pyproject.toml", backup_path)
        print(f"✅ Created backup: {backup_path}")
    
    # Write updated pyproject.toml
    with open("pyproject.toml", "w") as f:
        f.write(pyproject_content)
    
    print("✅ Updated pyproject.toml for system-wide installation")
    
    # Create installation instructions
    install_instructions = """# Brydo Installation Guide

## System-wide Installation with pipx (Recommended)

```bash
# Install pipx if you don't have it
python -m pip install --user pipx
python -m pipx ensurepath

# Install Brydo system-wide (from current directory)
pipx install .

# Or install from git repository
pipx install git+https://github.com/brydo/brydo.git

# Verify installation
bd --version
bd --help
```

## Alternative Installation Methods

### Direct pip install (global)
```bash
pip install .
```

### Development installation
```bash
# For development with all dependencies
pip install -e ".[dev]"

# Just performance monitoring tools
pip install -e ".[performance]"

# Everything
pip install -e ".[all]"
```

## Upgrading

```bash
# With pipx
pipx upgrade brydo

# Or reinstall latest
pipx uninstall brydo
pipx install git+https://github.com/brydo/brydo.git
```

## Uninstalling

```bash
# With pipx
pipx uninstall brydo

# With pip
pip uninstall brydo
```

## Verification

After installation, verify everything works:

```bash
# Check version
bd --version

# Initialize a test file
bd init ~/test-tasks.txt

# Add a test task
bd add "Test Brydo installation @test" ~/test-tasks.txt

# List tasks
bd list ~/test-tasks.txt

# Run benchmark
bd benchmark ~/test-tasks.txt

# Clean up
rm ~/test-tasks.txt
```

## System Requirements

- Python 3.8 or higher
- Operating System: Linux, macOS, or Windows
- ~10MB disk space for installation
- ~50MB RAM for typical usage (1000+ tasks)

## Package Information

- **Package Name**: `brydo`
- **Commands**: `bd`, `brydo` (both work identically)
- **Configuration**: Uses `todo.txt` files in any location
- **Performance**: Optimized for 1000+ tasks
- **Dependencies**: Minimal (PyYAML, Click, python-dateutil)
"""

    with open("INSTALL.md", "w") as f:
        f.write(install_instructions)
    
    print("✅ Created INSTALL.md with pipx installation instructions")
    
    print("\n🚀 Ready for system-wide installation!")
    print("\nTo install with pipx:")
    print("  pipx install .")
    print("\nTo test the package:")
    print("  python -m build")
    print("  pipx install dist/brydo-1.0.0-py3-none-any.whl")
    
    return True

if __name__ == "__main__":
    main()
