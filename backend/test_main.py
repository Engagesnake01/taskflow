import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app, get_db
from app import models
from app.database import Base

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture
def test_user():
    response = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "password": "testpass123"
        }
    )
    assert response.status_code == 200
    return response.json()

@pytest.fixture
def auth_headers(test_user):
    response = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "testpass123"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "TaskFlow API is running"}

def test_register_user():
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "username": "newuser",
            "full_name": "New User",
            "password": "password123"
        }
    )
    assert response.status_code == 200
    assert response.json()["email"] == "newuser@example.com"

def test_login_user():
    # First register a user
    client.post(
        "/auth/register",
        json={
            "email": "logintest@example.com",
            "username": "logintest",
            "full_name": "Login Test",
            "password": "testpass"
        }
    )
    
    # Then login
    response = client.post(
        "/auth/login",
        json={"email": "logintest@example.com", "password": "testpass"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_create_project(auth_headers):
    response = client.post(
        "/projects/",
        json={"title": "Test Project", "description": "A test project"},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Test Project"

def test_read_projects(auth_headers):
    # Create a project first
    client.post(
        "/projects/",
        json={"title": "Test Project", "description": "A test project"},
        headers=auth_headers
    )
    
    response = client.get("/projects/", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_create_task(auth_headers):
    # Create a project first
    project_response = client.post(
        "/projects/",
        json={"title": "Test Project", "description": "A test project"},
        headers=auth_headers
    )
    project_id = project_response.json()["id"]
    
    # Create a task
    response = client.post(
        f"/projects/{project_id}/tasks",
        json={
            "title": "Test Task",
            "description": "A test task",
            "status": "todo",
            "priority": "medium"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Test Task"

def test_update_task(auth_headers):
    # Create a project first
    project_response = client.post(
        "/projects/",
        json={"title": "Test Project", "description": "A test project"},
        headers=auth_headers
    )
    project_id = project_response.json()["id"]
    
    # Create a task
    task_response = client.post(
        f"/projects/{project_id}/tasks",
        json={
            "title": "Test Task",
            "description": "A test task",
            "status": "todo",
            "priority": "medium"
        },
        headers=auth_headers
    )
    task_id = task_response.json()["id"]
    
    # Update the task
    response = client.put(
        f"/tasks/{task_id}",
        json={"status": "in_progress"},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"

def test_unauthorized_access():
    response = client.get("/projects/")
    assert response.status_code == 401