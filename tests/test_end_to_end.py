"""
End-to-end test for the main application workflow.
"""
import os
from datetime import date
from src.main import main as otm_main # Rename to avoid conflict with pytest's main

def test_full_process_run(tmp_path, mocker):
    """
    Tests the full read -> parse -> sort -> compose -> write cycle.
    """
    # --- Setup ---
    # Mock date.today() to ensure the test is deterministic
    mock_today = date(2025, 8, 20)
    mocker.patch('src.parser.date.today', return_value=mock_today)

    # Create a dummy todo.txt in a temporary directory
    todo_filepath = tmp_path / "todo.txt"
    initial_content = [
        "###---todo---###",
        "task with priority p:1",
        "a simple task with no attributes",
        "task with a due date d:2025-08-25",
        "a higher priority task p:5",
        "###---todo end---###"
    ]
    todo_filepath.write_text("\n".join(initial_content))

    # Change the current working directory to the temp path
    # so the lock file is also created here.
    os.chdir(tmp_path)

    # --- Execution ---
    otm_main(todo_filepath=str(todo_filepath))

    # --- Verification ---
    # Read the content of the file after the script has run
    final_content = todo_filepath.read_text().strip().split('\n')
    
    # Define the expected order and format of the tasks
    expected_content = [
        "a higher priority task p:5 c:2025-08-20",
        "task with a due date p:0 c:2025-08-20 d:2025-08-25",
        "task with priority p:1 c:2025-08-20",
        "a simple task with no attributes p:0 c:2025-08-20",
    ]

    assert final_content == expected_content
