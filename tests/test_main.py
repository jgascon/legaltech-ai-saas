from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_read_root():
    """Verifica que el endpoint de bienvenida responde correctamente."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_upload_invalid_file_type():
    """Verifica que el sistema rechaza archivos que no son PDF."""
    files = {"file": ("test.txt", b"contenido de prueba", "text/plain")}
    response = client.post("/upload", files=files)

    assert response.status_code == 400
    assert "PDF" in response.json()["detail"]


def test_analyze_non_existent_document():
    """Verifica que el sistema devuelve un 404 si el documento no existe."""
    payload = {"document_id": 9999, "question": "¿Cuál es la penalización?"}
    response = client.post("/analyze", json=payload)

    assert response.status_code == 404
    assert "no existe" in response.json()["detail"].lower()
