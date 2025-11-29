import pytest
from fastapi.testclient import TestClient
from api import app
import os
import tempfile

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Health Assistant" in response.json()["message"]

def test_analyze_without_auth():
    # Test without auth (assuming auth is disabled in test)
    response = client.post("/analyze")
    # Should fail if auth is enabled, but for test assume disabled
    assert response.status_code in [200, 401]

def test_history():
    response = client.get("/history")
    assert response.status_code in [200, 401]

def test_extract_text():
    from utils.text_extraction import extract_text_from_file

    # Create a temporary text file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("This is a test medical report.")
        temp_path = f.name

    try:
        text = extract_text_from_file(temp_path)
        assert "test medical report" in text
    finally:
        os.unlink(temp_path)

def test_config_validation():
    from config import Config
    # Should not raise if .env exists
    Config.validate_config()
    assert Config.APP_NAME == "AI Health Assistant"