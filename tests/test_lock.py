"""
Tests for the file locking mechanism in src.lock.
"""
import os
from src.lock import acquire_lock, release_lock, LOCK_FILE

def test_lock_acquire_and_release(tmp_path):
    """
    Tests the basic acquire and release cycle of the lock.
    """
    # Change directory to temp path to contain the lock file
    os.chdir(tmp_path)

    # 1. Acquire lock
    assert acquire_lock() is True
    assert os.path.exists(LOCK_FILE)

    # 2. Try to acquire lock again (should fail)
    assert acquire_lock() is False

    # 3. Release lock
    release_lock()
    assert not os.path.exists(LOCK_FILE)

    # 4. Re-acquire lock (should succeed)
    assert acquire_lock() is True
    release_lock() # Cleanup

