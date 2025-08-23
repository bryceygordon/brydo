## Current Focus: Phase 7.3 - Automatic Ghost Task Creation

### Active Files:
- src/otm/processor.py
- src/otm/core.py
- tests/test_ghost_processor.py

### Next Steps:
- [ ] Implement GhostCreationProcessor to run during bd process
- [ ] Find regular tasks with r: rules and move them to ghosts section
- [ ] If recurrence is due today or in the past, spawn first task instance
