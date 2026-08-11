from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_read_root():
    """Check that the greeting endpoint is active and answers."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_upload_invalid_file_type():
    """Check to verify that the system rejects non-PDF files."""
    files = {"file": ("test.txt", b"contenido de prueba", "text/plain")}
    response = client.post("/upload", files=files)

    assert response.status_code == 400
    assert "PDF" in response.json()["detail"]


def test_analyze_non_existent_document():
    """Check that the system returns 404 if the given file does not exist."""
    payload = {"document_id": 9999, "question": "What is the penalty?"}
    response = client.post("/analyze", json=payload)

    assert response.status_code == 404
    assert "does not exist" in response.json()["detail"].lower()
