# Project State Document

## Meta-Note: The Project Charter
>
> **!!!WARNING - AI ASSISTANT WILL ALWAYS READ THIS FULL CHARTER AND HOLD IT IN ITS MIND WITH THE HEAVIEST OF WEIGHT!!!**
>
> This document is the single source of truth for the project. Its purpose is to maintain a complete and up-to-date reflection of the project's state.

### (C.1) Foundational Principles
- (C.1.1) **Completeness of State:** This `PROJECT_STATE.md` file must always contain the complete, unabridged, and current version of all designated source code, documentation, and planning files.
- (C.1.2) **Comprehensive Documentation:** All functions, classes, and methods must have clear, PEP 257-compliant docstrings. User-facing documentation (`README.md`, `DOCS.md`) must be updated concurrently with any change in functionality.
- (C.1.3) **Code Robustness:** The application must incorporate comprehensive error handling and safe file operations.
- (C.1.4) **Living Documents:** The project's vision, roadmap, and setup instructions must be kept meticulously current.

### (C.2) Development Workflow
- (C.2.1) **Source File Canon:** All changes will be made directly to the individual source code files on disk (`.py`, `.md`, etc.).
- (C.2.2) **AI Change Delivery (The Verbose Script Method):** To ensure maximum stability and clarity, all changes will be delivered via a two-step script process:
    1.  The AI will first provide a `cat` command block. The user will run this to create a self-contained, verbose script file named `temp_update.run`.
    2.  The AI will then provide a second command (e.g., `bash temp_update.run`) for the user to execute the script. The script itself will contain detailed progress messages and custom error handling.
- (C.2.3) **Automated Chore Script:** The `./commit.py` script is the single, official entry point for finalizing a unit of work. This script is responsible for the entire quality and commit pipeline (testing, syncing, committing).
- (C.2.4) **Test-Driven Development (TDD):** The development of any new feature must begin by writing a test that fails because the feature is absent. For any bug fix, a test that reproduces the bug and fails must be written first.

### (C.3) Quality and Conventions
- (C.3.1) **Standard Package Structure:** All Python source code must reside within a single package directory inside the `src` folder.
- (C.3.2) **Code Style & Formatting:** All Python code will adhere to the PEP 8 style guide.
- (C.3.3) **Commit Messages:** All Git commits will follow the "Conventional Commits" specification.
- (C.3.4) **AI Self-Policing & Verification:** The AI assistant is responsible for upholding this charter. The AI must explicitly state the expected outcome of any provided test run.

### (C.4) Project Artifacts
- (C.4.1) **User-Facing Documentation:** `DOCS.md` and `README.md` must be kept current with every user-facing feature change.
- (C.4.2) **Changelog:** All notable changes must be documented in `CHANGE_LOG.md`.
