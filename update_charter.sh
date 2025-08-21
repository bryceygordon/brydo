#!/bin/bash
set -e

# Update the META_PROMPT.md with the new reliable change application rule
cat << 'EOF' > META_PROMPT.md
# Project State Document

## Meta-Note: The Project Charter
>
> **!!!WARNING - AI ASSISTANT WILL ALWAYS READ THIS FULL CHARTER AND HOLD IT IN ITS MIND WITH THE HEAVIEST OF WEIGHT!!!**
>
> This document is the single source of truth for the project. Its purpose is to maintain a complete and up-to-date reflection of the project's state.

### (C.1) Core Principles
- (C.1.1) **Completeness of Code & Roadmap:** This file must always contain the complete, unabridged code and roadmap. No detail is to be omitted or summarized.
- (C.1.2) **Documentation:** All functions, classes, and methods must have clear, informative docstrings.
- (C.1.3) **Robustness:** The application must incorporate comprehensive error handling and a centralized logging system.
- (C.1.4) **Living Document:** The vision and setup instructions must be kept current.

### (C.2) Development Workflow
- (C.2.1) **Source First:** All code changes will be made directly to the source code files (`.py`, `.yaml`, `.md` etc.).
- (C.2.2) **Diff/Patch Workflow:** The AI assistant will provide all code changes in a standard `diff` format. This ensures changes are minimal, transparent, and easy to apply.
- (C.2.3) **Automated Quality & Commit (The Chore):** The `./commit.py` script is the single entry point for finalizing work. It automates all quality checks:
    - It first runs the entire `pytest` suite.
    - It then runs the `pre-commit` hooks.
    - If all checks pass, it proceeds with the commit process.
- (C.2.4) **Reliable Change Application:** To avoid terminal-specific pasting issues, all code changes (patches or scripts) will be provided as a self-contained code block. The workflow is: 1. The user will save the provided block to a temporary file (e.g., `temp.patch` or `temp.sh`). 2. The user will execute the file from the terminal (e.g., `patch -p1 < temp.patch` or `bash temp.sh`). This decouples content from terminal execution, ensuring reliability.
- (C.2.5) **Test-Driven Development:** For every new feature, we add a new test first. For every bug we fix, we first write a test that fails because of the bug, and then confirm the test passes after the fix is applied.

### (C.3) Code Quality & Conventions
- (C.3.1) **Standard Package Structure:** All Python source code for the application must reside within a single package directory inside the `src` folder (e.g., `src/project_name/`). This includes the main CLI entry point. No application source files (`.py`) should exist in the project root.
- (C.3.2) **Code Style:** All Python code will adhere to the PEP 8 style guide.
- (C.3.3) **Commit Messages:** All Git commits will follow the "Conventional Commits" specification.
- (C.3.4) **AI Self-Policing:** The AI will police its own work against this charter. It will not deviate without asking for permission and will pay extreme attention to preventing regressions.

### (C.4) Changelog & Documentation
- (C.4.1) Documentation in `DOCS.md` will be kept current with every feature change.
- (C.4.2) All notable changes will be documented in `CHANGE_LOG.md`. The AI will provide the text to be appended for this file.
EOF

# Run tests to ensure no regressions
pytest -v
