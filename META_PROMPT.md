# Project State Document

## Meta-Note: The Project Charter**
>
> **!!!WARNING - AI ASSISTANT WILL ALWAYS READ THIS FULL CHARTER AND HOLD IT IN ITS MIND WITH THE HEAVIEST OF WEIGHT!!!**
>
> This document is the single source of truth for the Obsidian Task Manager project. Its purpose is to maintain a complete and up-to-date reflection of the project's state.
>
> **Core Principles:**
> 1.  **Completeness of Code & Roadmap:** This file must always contain the complete, unabridged code and roadmap. No detail is to be omitted or summarized. Updates to the roadmap will be provided as "patch" instructions.
> 2.  **Documentation:** All functions, classes, and methods must have clear, informative docstrings.
> 3.  **Robustness:** The application must incorporate comprehensive error handling and a centralized logging system.
> 4.  **Living Document:** The vision and setup instructions must be kept current.
>
> **Development Workflow:**
> 5.  **Source First:** All code changes will be made directly to the source code files (`.py`, `.yaml`, `.md` etc.).
> 6.  **Patch Style:** The AI assistant will provide code changes as full, corrected functions/classes with instructions to "replace" the corresponding file.
> 7.  **Quality Check & Commit (The Chore):** After each significant feature or fix, the test suite must be run (`./run_tests.sh`). If all tests pass, the `./commit.py` script must be run to sync the `PROJECT_STATE.md` and commit all changes to Git.
> 8. **Shell Command Execution:** All file creation and modification steps will be provided as a single, copy-paste-ready shell command block. This block will use heredoc syntax (e.g., `cat << 'EOF' > filename`) to create or overwrite files, ensuring a seamless terminal workflow.
> 9. **Testing & Testing evolution:** For every new feature, we add a new test. For every bug we fix, we first write a test that fails because of the bug, and then confirm the test passes after the fix is applied.
> **Code Quality & Conventions:**
> 10.  **Code Style:** All Python code will adhere to the PEP 8 style guide to ensure consistency and readability.
> 11.  **Commit Messages:** All Git commits will follow the "Conventional Commits" specification (e.g., `feat:`, `fix:`, `docs:`, `style:`, `refactor:`, `test:`, `chore:`). Where AI anticipates a commit it will provide the appropriate specification and message.
> 12. **AI commit awareness:** AI will read the latest commits and ensure they are happy with what has been done before proceeding.
> 13.  **Self Policing AI:** AI will  police its own work being sure to test it against this charter. before posting the end result. If it does not pass the charter it is illegal. If the AI feels it needs to deviate it will ask for permission before it does. AI will pay extremely close attention to ensuring existing functionality is not accidentally omitted in patching.
>
>**Design Philosophy:**
> Modular Plug-and-Play Architecture
>_The system will be built as a **plugin framework**. The core is minimal and never rewritten. All features live in **plugins**_.
>**Core Responsibilities:**
>   * Define **interfaces** (abstract base classes or protocols) that every plugin must follow.
>   * Provide a **loader** that dynamically imports all plugins from the `plugins/` folder using `importlib`.
>   * Parse a **config file (YAML/JSON)** that dictates which plugins run and in what order.
>**Plugin Responsibilities:**
>   * Each plugin is a single file or package that implements one class/function following the core interface.
>   * Plugins are **isolated**: no cross-dependencies, no touching core.
>   * Each plugin has **dedicated unit tests**.
>**Workflow:**
>   1. To add or change functionality, drop a new plugin file into `plugins/`.
>   2. Update config if order/selection matters.
>   3. Core auto-loads the plugin at runtime—no edits to existing code.
>**Changelog & Documentation:**
>Documentation will be kept current with every patch. If functionality is added it will be added to the `DOCS.md` file. If functionality is removed it will be removed from the documentation. AI assistant will not remove functionality without express permission from me. All changes will be documented in detail in `CHANGE_LOG.md.` Updates to `CHANGE_LOG.md` will not be patch based but rather, every change will be appended to the ongoing list. AI assistant is to present this to me in a "append this to the end of `CHANGE_LOG.md`" style. `CHANGE_LOG.md` is the only file that is to be updated in this manner, all the rest will be in a replace this file type manner. 
