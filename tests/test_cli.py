"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm.cli import cli
import os
import pytest

@pytest.fixture
def mock_home_dir(mocker, tmp_path):
    """Mocks pathlib.Path.home() to use the test's temp directory."""
    # Only patch during tests, not in production
    mock_home = mocker.patch('pathlib.Path.home', return_value=tmp_path)
    # Also patch the Path.home used in brydo_config
    mocker.patch('otm.brydo_config.Path.home', return_value=tmp_path)
    return tmp_path

