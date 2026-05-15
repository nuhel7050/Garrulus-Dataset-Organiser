"""
Pytest configuration and fixtures for the Garrulus Dataset Organiser tests.
"""

import os
import pytest
import sqlite3
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
TEST_DB_PATH = PROJECT_ROOT / "campaign_db.db"

@pytest.fixture(scope="function")
def clean_test_db():
    """
    Fixture to ensure a clean test database for each test.
    Removes the test database file if it exists.
    """
    # Remove test database if it exists
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    
    # Set up a basic campaign and flight for testing
    from campaign_db import CampaignDB
    db = CampaignDB()
    success, campaign_id = db.add_campaign("Test Campaign", "Test Description", "Test Location")
    flight_data = {
        'id': 'TEST-FLIGHT-001',
        'campaign_id': campaign_id,
        'flight_type': 'mavic2',
        'flight_number': '001',
        'pilot': 'Test Pilot',
        'date': '2024-01-01',
        'location': 'Test Location',
        'takeoff_time': '10:00:00'
    }
    db.add_flight(flight_data)
    
    yield
    
    # Cleanup after test
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

@pytest.fixture(scope="function")
def test_files_dir():
    """Fixture to provide the test files directory path."""
    return PROJECT_ROOT / "test_files" 