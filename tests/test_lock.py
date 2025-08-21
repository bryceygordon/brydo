"""
Tests for the file locking mechanism in otm/lock.py.
"""
import os
from otm.lock import acquire_lock, release_lock, LOCK_FILE

def test_lock_acquire_and_release(tmp_path):
    os.chdir(tmp_path)
    assert acquire_lock() is True
    assert os.path.exists(LOCK_FILE)
    assert acquire_lock() is False
    release_lock()
    assert not os.path.exists(LOCK_FILE)
    assert acquire_lock() is True
    release_lock()
