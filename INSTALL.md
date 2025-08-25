# Brydo Installation Guide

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
