import os, sys
os.environ["SKIP_DB_INIT"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from app import app

client = app.test_client()

def test_health():
    assert client.get("/api/health").status_code == 200

def test_empty_title_rejected():
    assert client.post("/api/tasks", json={"title": " "}).status_code == 400

def test_bad_priority_rejected():
    assert client.post("/api/tasks", json={"title": "x", "priority": "zzz"}).status_code == 400

def test_project_needs_name():
    assert client.post("/api/projects", json={}).status_code == 400
