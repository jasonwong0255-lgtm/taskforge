import os
import sys
from pathlib import Path

os.environ["TASKFORGE_DATABASE"] = str(Path(__file__).parent / "test_taskforge.db")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.database import initialize_database
from app.main import app
from app.seed import reset_demo_data


client = TestClient(app)
initialize_database()
reset_demo_data()


def auth_headers() -> dict[str, str]:
    response = client.post(
        "/auth/login",
        json={"email": "demo@taskforge.dev", "password": "demo1234"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_successful_login():
    response = client.post(
        "/auth/login",
        json={"email": "demo@taskforge.dev", "password": "demo1234"},
    )
    assert response.status_code == 200
    assert response.json()["token"]
    assert "simulated" in response.json()["simulated_data_notice"].lower()


def test_invalid_login():
    response = client.post(
        "/auth/login",
        json={"email": "demo@taskforge.dev", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_project_creation():
    headers = auth_headers()
    response = client.post(
        "/projects",
        headers=headers,
        json={
            "workspace_id": 1,
            "name": "Documentation Hub",
            "key": "DOCS",
            "description": "Track documentation improvements for the simulated team.",
            "owner_id": 2,
            "status": "active",
        },
    )
    assert response.status_code == 201
    assert response.json()["key"] == "DOCS"


def test_issue_creation_update_delete():
    headers = auth_headers()
    create_response = client.post(
        "/issues",
        headers=headers,
        json={
            "project_id": 1,
            "title": "Add release notes validation",
            "description": "Validate release note fields before moving an issue to review.",
            "issue_type": "Task",
            "status": "To Do",
            "priority": "High",
            "assignee_id": 3,
            "labels": "release,validation",
            "due_date": "2026-08-01",
        },
    )
    assert create_response.status_code == 201
    issue = create_response.json()

    update_response = client.put(
        f"/issues/{issue['id']}",
        headers=headers,
        json={**issue, "status": "In Progress", "priority": "Critical"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "In Progress"
    assert update_response.json()["priority"] == "Critical"

    delete_response = client.delete(f"/issues/{issue['id']}", headers=headers)
    assert delete_response.status_code == 204
    assert client.get(f"/issues/{issue['id']}", headers=headers).status_code == 404


def test_search_and_filtering():
    headers = auth_headers()
    response = client.get("/issues?search=automation&priority=Critical", headers=headers)
    assert response.status_code == 200
    issues = response.json()
    assert issues
    assert all("automation" in f"{issue['title']} {issue['description']} {issue['labels']}".lower() for issue in issues)
    assert all(issue["priority"] == "Critical" for issue in issues)


def test_comment_creation():
    headers = auth_headers()
    response = client.post(
        "/issues/1/comments",
        headers=headers,
        json={"author_id": 1, "body": "Demo comment from the automated test suite."},
    )
    assert response.status_code == 201
    assert response.json()["body"].startswith("Demo comment")


def test_demo_reset():
    headers = auth_headers()
    response = client.post("/admin/reset-demo-data", headers=headers)
    assert response.status_code == 200
    dashboard = client.get("/dashboard", headers=headers)
    assert dashboard.status_code == 200
    assert dashboard.json()["active_projects"] == 3
