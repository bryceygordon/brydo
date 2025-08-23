#!/usr/bin/env python3
"""
update_meta_prompt.py - Update META_PROMPT.md to include ai_sync workflow
"""

content = '''# Project State Document

## Meta-Note: The Project Charter
> **!!!WARNING - AI ASSISTANT WILL ALWAYS READ THIS FULL CHARTER AND HOLD IT IN ITS MIND WITH THE HEAVIEST OF WEIGHT!!!**
>
> This document is the single source of truth for the project. Its purpose is to maintain a complete and up-to-date reflection of the project's state.

### (C.1) Foundational Principles
- (C.1.1) **Completeness of State:** This `PROJECT_STATE.md` file must always contain the complete, unabridged, and current version of all designated source code, documentation, and planning files.
- (C.1.2) **Comprehensive Documentation:** All functions, classes, and methods must have clear, PEP 257-compliant docstrings. User-facing documentation (`README.md`, `DOCS.md`) must be updated concurrently with any change in functionality.
- (C.1.3) **Code Robustness:** The application must incorporate comprehensive error handling and safe file operations.
- (C.1.4) **Living Documents:** The project's vision, roadmap, and setup instructions must be kept meticulously current.

### (C.2) Development Workflow - USING AI_SYNC
- (C.2.1) **Source File Canon:** All changes will be made directly to the individual source code files on disk (`.py`, `.md`, etc.).
- (C.2.2) **AI Sync Tool:** All code changes MUST be delivered through the `ai_sync.py` tool:
    1. AI provides self-contained Python update scripts
    2. Scripts use function signature matching to identify code sections
    3. Scripts create backups before modification
    4. Scripts apply precise changes to multiple files atomically
    5. Scripts MUST run `pytest -xvs` to verify changes
    6. User applies scripts via: `python ai_sync.py -i` (interactive mode)
- (C.2.3) **Script Requirements:** Every update script must:
    - Start with `#!/usr/bin/env python3`
    - Include descriptive docstring
    - Create backups of modified files
    - Use precise regex or string matching
    - Run tests at the end
    - Report success/failure clearly
- (C.2.4) **Automated Chore Script:** The `./commit.py` script is the single, official entry point for finalizing a unit of work.
- (C.2.5) **Test-Driven Development (TDD):** Every feature begins with a failing test. Every bug fix begins with a test that reproduces the bug.

### (C.3) Quality and Conventions
- (C.3.1) **Standard Package Structure:** All Python source code must reside within a single package directory inside the `src` folder.
- (C.3.2) **Code Style & Formatting:** All Python code will adhere to the PEP 8 style guide.
- (C.3.3) **Commit Messages:** All Git commits will follow the "Conventional Commits" specification.
- (C.3.4) **AI Self-Policing & Verification:** The AI assistant is responsible for upholding this charter and must explicitly state expected test outcomes.

### (C.4) Project Artifacts
- (C.4.1) **User-Facing Documentation:** `DOCS.md` and `README.md` must be kept current with every user-facing feature change.
- (C.4.2) **Changelog:** All notable changes must be documented in `CHANGE_LOG.md`.
- (C.4.3) **Feature Completeness:** Each feature unit includes implementation, tests, and documentation updates as a single deliverable.

### (C.5) AI_SYNC Workflow Process
1. **AI generates update script** as a complete Python file
2. **User runs:** `python ai_sync.py -i`
3. **User selects option 2:** Apply Python update script
4. **User pastes script** (option m) or loads from file (option f)
5. **Script executes** with automatic testing
6. **If tests pass:** Continue to next change
7. **If tests fail:** Use rollback option (7) if needed
8. **When feature complete:** Run commit.py (option 8)

### (C.6) Script Archive
All executed scripts are archived in `ai_scripts/archive/` for:
- Success tracking in `success/` subdirectory
- Failure debugging in `failed/` subdirectory
- Rollback capability via timestamped scripts
'''

with open('META_PROMPT.md', 'w') as f:
    f.write(content)

print("✅ Updated META_PROMPT.md with ai_sync workflow")
