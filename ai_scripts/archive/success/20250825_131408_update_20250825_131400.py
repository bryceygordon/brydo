#!/usr/bin/env python3
"""
Fix pyproject.toml TOML syntax error - unclosed array
"""

def main():
    """Create a clean, working pyproject.toml"""
    
    # Simple, clean pyproject.toml that definitely works
    pyproject_content = """[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "brydo"
version = "1.0.0"
description = "A powerful todo.txt-based task management system"
readme = "README.md"
requires-python = ">=3.8"
license = {text = "MIT"}
authors = [
    {name = "Brydo Development Team"}
]
keywords = ["todo", "task-management", "productivity", "cli"]
classifiers = [
    "Development Status :: 5 - Production/Stable",
    "Intended Audience :: End Users/Desktop",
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
    "Environment :: Console"
]
dependencies = [
    "PyYAML>=6.0.1",
    "click>=8.1.7",
    "python-dateutil>=2.8.0"
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-mock>=3.0.0",
    "psutil>=5.8.0"
]

[project.urls]
Homepage = "https://github.com/brydo/brydo"
Repository = "https://github.com/brydo/brydo"

[project.scripts]
bd = "otm.cli:main"
brydo = "otm.cli:main"

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
include = ["otm*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = ["-v"]
"""

    import os
    import shutil
    from datetime import datetime
    
    # Backup existing file
    if os.path.exists("pyproject.toml"):
        backup_path = f"pyproject.toml.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2("pyproject.toml", backup_path)
        print(f"✅ Created backup: {backup_path}")
    
    # Write clean TOML
    with open("pyproject.toml", "w") as f:
        f.write(pyproject_content)
    
    print("✅ Fixed pyproject.toml")
    
    # Test TOML syntax
    try:
        import tomllib
        with open("pyproject.toml", "rb") as f:
            tomllib.load(f)
        print("✅ TOML syntax is valid")
    except Exception as e:
        print(f"❌ TOML syntax error: {e}")
        return False
    
    # Quick entry point check
    print("\n🔍 Checking entry points...")
    try:
        # Try importing the CLI module
        import sys
        import os
        sys.path.insert(0, os.path.join(os.getcwd(), "src"))
        from otm.cli import main
        print("✅ CLI entry point found")
    except ImportError as e:
        print(f"⚠️  CLI entry point issue: {e}")
        print("   Checking if it should be 'otm.cli:cli' instead...")
        try:
            from otm.cli import cli
            print("✅ Found 'cli' function - updating entry point...")
            
            # Update entry point
            content = pyproject_content.replace(
                'bd = "otm.cli:main"',
                'bd = "otm.cli:cli"'
            ).replace(
                'brydo = "otm.cli:main"', 
                'brydo = "otm.cli:cli"'
            )
            
            with open("pyproject.toml", "w") as f:
                f.write(content)
            print("✅ Updated entry points to use 'cli' function")
            
        except ImportError:
            print("❌ Neither 'main' nor 'cli' function found in otm.cli")
            return False
    
    print("\n🚀 Ready to test installation:")
    print("  pipx install .")
    
    return True

if __name__ == "__main__":
    main()
