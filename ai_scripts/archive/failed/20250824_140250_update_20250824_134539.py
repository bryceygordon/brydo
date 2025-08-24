📝 Saved script to ai_scripts/update_20250824_134539.py
🚀 Executing update_20250824_134539.py...
✅ Script executed successfully
--- Appending test to tests/test_display_system.py ---
Successfully appended new test to tests/test_display_system.py

--- Running tests ---
--- Test Output ---
============================= test session starts ==============================
platform linux -- Python 3.13.7, pytest-8.4.0, pluggy-1.6.0 -- /home/bryceg/sync/scripts/brydo/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/bryceg/sync/scripts/brydo
configfile: pyproject.toml
plugins: mock-3.14.0
collecting ... collected 7 items

tests/test_display_system.py::TestTagInheritance::test_filtering_by_parent_tag_includes_children PASSED
tests/test_display_system.py::TestTagInheritance::test_private_tagged_children_are_excluded PASSED
tests/test_display_system.py::TestColorConfiguration::test_task_with_configured_tag_is_colorized PASSED
tests/test_display_system.py::TestColorConfiguration::test_color_hierarchy_applies_highest_priority_color PASSED
tests/test_display_system.py::TestColorConfiguration::test_priority_color_overrides_regular_tag_color PASSED
tests/test_display_system.py::TestVirtualTagExposure::test_virtual_tags_are_exposed_when_configured FAILED

=================================== FAILURES ===================================
_____ TestVirtualTagExposure.test_virtual_tags_are_exposed_when_configured _____

self = <tests.test_display_system.TestVirtualTagExposure object at 0x7bfabff28910>

    def test_virtual_tags_are_exposed_when_configured(self):
        """
        If `expose_virtual_tags` is true, virtual tags should be appended
        to the composed task line.
        """
        # Arrange
        from otm.composer import Composer
        from otm.task import Task
    
        task = Task(
            raw_line="A task with a virtual tag",
            description="A task with a virtual tag",
            virtual_tags=['@@due', '@@child']
        )
        # In a real scenario, this would come from the Config object.
        # We pass it directly to the composer for this test.
        config = {'expose_virtual_tags': True}
>       composer = Composer(config)
                   ^^^^^^^^^^^^^^^^
E       TypeError: Composer() takes no arguments

tests/test_display_system.py:150: TypeError
=========================== short test summary info ============================
FAILED tests/test_display_system.py::TestVirtualTagExposure::test_virtual_tags_are_exposed_when_configured
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
========================= 1 failed, 5 passed in 0.04s ==========================



❌ The tests did not fail as expected.

📦 Archived to ai_scripts/archive/success/20250824_140210_update_20250824_134539.py
