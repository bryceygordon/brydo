# HANDOVER DOCUMENT - Brydo Task Manager Project

## Current Status
**Date:** 2025-08-23
**Phase:** 7.1 - Ghost Task Management (90% complete)
**Workflow:** Using ai_sync.py for all code changes

## IMMEDIATE ACTION REQUIRED

### Critical Bug Fix Needed
There's a syntax error in `src/otm/processor.py` line 216 - an unterminated f-string literal. The fix:

```python
# BROKEN (line 216):
rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}
RRULE:{';'.join(rule_parts)}"

# FIXED:
rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\nRRULE:{';'.join(rule_parts)}"
```

Also fix duplicate code in `src/otm/core.py` - the process_tasks function has duplicate exception handling.

## Project Context

### What We're Building

Brydo is a text-file-based task manager that processes `todo.txt` files with advanced features:

- Ghost tasks (recurring task templates)
- Parent-child task relationships
- Virtual tags (@@blocked, @@due, etc.)
- Constructors for task templates
- Postpone functionality

### Current Feature: Ghost Task Management

**Goal:** Tasks with recurrence rules (r:freq=daily) should:

1. Be moved to ###---ghosts---### section
2. Spawn instances when due
3. Handle parent-child relationships properly

**Status:**

- ✅ GhostCreationProcessor implemented
- ✅ Core.py updated to write ghosts section
- ✅ Parser adds @@ghost virtual tag
- ❌ Children not spawning correctly with parents
- ❌ Syntax error preventing tests from running

## Development Workflow

### MANDATORY: Use ai_sync.py

ALL code changes must go through ai_sync.py:

```bash
python ai_sync.py -i
# Select option 2 (Apply Python update script)
# Provide script that:
# - Creates backups
# - Makes targeted changes
# - Runs tests
```

### Testing First

Every change needs tests:

- Use fixtures from `tests/conftest.py`
- Mock dates with `mocked_today` fixture
- Use `todo_file_factory` for test files

## Next Steps

### 1. Fix Immediate Errors (15 min)

Create script to fix syntax error and duplicate code:

```python
#!/usr/bin/env python3
"""fix_syntax_errors.py - Fix processor syntax and core duplicates"""
# Fix the f-string on line 216
# Remove duplicate code in core.py process_tasks
# Run tests to verify
```

### 2. Complete Ghost Children Feature (30 min)

The test `test_ghost_children_spawn_with_parent` is failing because children aren't being properly parsed from this format:

```
Project review r:freq=weekly
    - Review code
    - Update docs
```

Need to ensure Parser creates parent-child relationships for "- " style children.

### 3. Integration Testing (15 min)

- Test with real todo.txt file
- Verify `bd process` command works
- Check ghosts section is written correctly

### 4. Move to Next Feature (7.2)

Once ghost management complete:

- Update WORKING_SET.md
- Start Feature 7.2: Intelligent Project Management
- CascadeCompletionProcessor
- @@project and @@child virtual tags

## Key Files to Focus On

### Core Implementation

- `src/otm/processor.py` - GhostCreationProcessor (HAS BUG)
- `src/otm/core.py` - process_tasks function (HAS DUPLICATE CODE)
- `src/otm/parser.py` - Task parsing logic

### Tests

- `tests/test_ghost_processor.py` - Main ghost tests
- `tests/test_ghost_children_comprehensive.py` - Children tests

### Infrastructure

- `ai_sync.py` - Development tool (USE THIS)
- `META_PROMPT.md` - Project charter
- `ROADMAP.md` - Feature specifications

## Common Commands

```bash
# Run ai_sync
python ai_sync.py -i

# Run specific test
pytest tests/test_ghost_processor.py -xvs

# Run all tests
pytest -xvs

# Process a todo file
bd process --file ~/todo.txt

# View recent scripts
ls -la ai_scripts/archive/success/
```

## Important Notes

1. **Parent-child parsing**: The parser needs to handle both indented tasks and "- " list style children
2. **Ghost spawning**: When a ghost spawns, children should maintain relative date offsets
3. **Section writing**: Both todo and ghosts sections must be written during process_tasks
4. **Virtual tags**: All ghost section tasks get @@ghost tag automatically

## Questions Resolved

- Ghost tasks CAN have children
- Children spawn with parent maintaining date relationships
- Max 3 overdue instances spawn
- Task numbers are NOT hierarchical (no 4.1, 4.2)
- @@project tag for parents, @@child for children

## Contact/Resources

- Project is self-contained
- All config in todo.txt file itself
- No external dependencies beyond Python packages
- Test suite should guide implementation

Good luck! The project is well-structured and close to completing this feature. Fix the syntax error first, then the failing test should guide you to what needs implementing.
