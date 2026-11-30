from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/api/health").json()["status"] == "ok"

def test_classify():
    result = client.post("/api/classify", json={"text":"People are spitting paan at our bus stop"}).json()
    assert result["category"] == "Public spitting & sanitation"

def test_report_lifecycle():
    created = client.post("/api/reports", json={"description":"Garbage is dumped beside the bus stop", "category":"Garbage & littering", "location":"Haveri bus stand", "language":"English"})
    assert created.status_code == 201
    report_id = created.json()["id"]
    assert client.get(f"/api/reports/{report_id}").status_code == 200
    assert client.patch(f"/api/reports/{report_id}/status", json={"status":"Under review"}).json()["status"] == "Under review"
    assert client.get("/api/analytics").json()["total"] >= 1
