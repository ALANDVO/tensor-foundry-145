"""
API tests for Tensor Foundry-145 FastAPI backend.
"""
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    """Root endpoint returns API info."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Tensor Foundry-145 API"
    assert data["version"] == "0.1.0"


def test_health_check():
    """Health check returns healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_create_pane():
    """Create a new pane successfully."""
    response = client.post(
        "/api/v1/panes",
        json={
            "id": "pane-test-1",
            "title": "Test Pane",
            "content": "hello world",
            "x": 0,
            "y": 0,
            "width": 80,
            "height": 24,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"
    assert data["pane_id"] == "pane-test-1"


def test_create_pane_duplicate_id():
    """Create a pane with duplicate ID returns 409."""
    # First creation
    client.post(
        "/api/v1/panes",
        json={
            "id": "pane-dup-1",
            "title": "First",
            "content": "first",
            "x": 0,
            "y": 0,
            "width": 80,
            "height": 24,
        },
    )
    # Second creation with same ID should fail
    response = client.post(
        "/api/v1/panes",
        json={
            "id": "pane-dup-1",
            "title": "Second",
            "content": "second",
            "x": 0,
            "y": 0,
            "width": 80,
            "height": 24,
        },
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_get_pane():
    """Get a specific pane by ID."""
    # First create a pane
    client.post(
        "/api/v1/panes",
        json={
            "id": "pane-get-1",
            "title": "Get Me",
            "content": "content",
            "x": 10,
            "y": 10,
            "width": 40,
            "height": 10,
        },
    )
    # Now get it
    response = client.get("/api/v1/panes/pane-get-1")
    assert response.status_code == 200
    data = response.json()
    assert data["pane_id"] == "pane-get-1"
    assert data["data"]["title"] == "Get Me"


def test_get_pane_404():
    """Get a non-existent pane returns 404."""
    response = client.get("/api/v1/panes/nonexistent-pane")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_delete_pane():
    """Delete a pane."""
    # Create then delete
    client.post(
        "/api/v1/panes",
        json={
            "id": "pane-del-1",
            "title": "Delete Me",
            "content": "to be deleted",
            "x": 0,
            "y": 0,
            "width": 80,
            "height": 24,
        },
    )
    response = client.delete("/api/v1/panes/pane-del-1")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "deleted"
    assert data["pane_id"] == "pane-del-1"


def test_create_workspace():
    """Create a new workspace."""
    response = client.post(
        "/api/v1/workspaces",
        json={
            "id": "ws-test-1",
            "name": "Test Workspace",
            "panes": [],
            "active_pane": None,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"
    assert data["workspace_id"] == "ws-test-1"


def test_create_workspace_duplicate_id():
    """Create a workspace with duplicate ID returns 409."""
    # First creation
    client.post(
        "/api/v1/workspaces",
        json={
            "id": "ws-dup-1",
            "name": "First",
            "panes": [],
            "active_pane": None,
        },
    )
    # Second creation with same ID should fail
    response = client.post(
        "/api/v1/workspaces",
        json={
            "id": "ws-dup-1",
            "name": "Second",
            "panes": [],
            "active_pane": None,
        },
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_get_workspace():
    """Get a specific workspace by ID."""
    client.post(
        "/api/v1/workspaces",
        json={
            "id": "ws-get-1",
            "name": "Get Workspace",
            "panes": [],
            "active_pane": None,
        },
    )
    response = client.get("/api/v1/workspaces/ws-get-1")
    assert response.status_code == 200
    data = response.json()
    assert data["workspace_id"] == "ws-get-1"
    assert data["data"]["name"] == "Get Workspace"


def test_get_workspace_404():
    """Get a non-existent workspace returns 404."""
    response = client.get("/api/v1/workspaces/nonexistent-ws")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_create_session():
    """Create a new session."""
    response = client.post(
        "/api/v1/sessions",
        json={
            "id": "sess-test-1",
            "name": "Test Session",
            "workspaces": [],
            "current_workspace": None,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"
    assert data["session_id"] == "sess-test-1"



def test_delete_workspace():
    """Delete a workspace."""
    # Create then delete
    response = client.post(
        "/api/v1/workspaces",
        json={
            "id": "ws-del-1",
            "name": "Delete Me",
            "panes": [],
            "active_pane": None,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "created"
    assert data["workspace_id"] == "ws-del-1"

    # Now delete it
    response = client.delete(f"/api/v1/workspaces/ws-del-1")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "deleted"
    assert data["workspace_id"] == "ws-del-1"



def test_delete_workspace_404():
    """Get a non-existent workspace returns 404."""
    response = client.delete("/api/v1/workspaces/nonexistent-ws")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]
def test_create_session_duplicate_id():
    """Create a session with duplicate ID returns 409."""
    # First creation
    client.post(
        "/api/v1/sessions",
        json={
            "id": "sess-dup-1",
            "name": "First",
            "workspaces": [],
            "current_workspace": None,
        },
    )
    # Second creation with same ID should fail
    response = client.post(
        "/api/v1/sessions",
        json={
            "id": "sess-dup-1",
            "name": "Second",
            "workspaces": [],
            "current_workspace": None,
        },
    )
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_get_sessions():
    """Get all sessions."""
    response = client.get("/api/v1/sessions")
    assert response.status_code == 200
    data = response.json()
    assert "sessions" in data
    assert "count" in data


def test_pane_validation_width_too_large():
    """Pane width exceeding max returns validation error."""
    response = client.post(
        "/api/v1/panes",
        json={
            "id": "pane-bad-width",
            "title": "Bad Width",
            "content": "x",
            "x": 0,
            "y": 0,
            "width": 600,  # exceeds max of 500
            "height": 24,
        },
    )
    # Pydantic V2 should reject this
    assert response.status_code == 422


def test_pane_validation_height_too_small():
    """Pane height below min returns validation error."""
    response = client.post(
        "/api/v1/panes",
        json={
            "id": "pane-bad-height",
            "title": "Bad Height",
            "content": "x",
            "x": 0,
            "y": 0,
            "width": 80,
            "height": 0,  # below min of 1
        },
    )
    assert response.status_code == 422


def test_get_pane_after_delete():
    """Get a pane that was deleted returns 404."""
    client.post(
        "/api/v1/panes",
        json={
            "id": "pane-del-then-get",
            "title": "Temp",
            "content": "temp",
            "x": 0,
            "y": 0,
            "width": 80,
            "height": 24,
        },
    )
    client.delete("/api/v1/panes/pane-del-then-get")
    response = client.get("/api/v1/panes/pane-del-then-get")
    assert response.status_code == 404
