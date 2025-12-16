import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from app.core.database import get_db, Base, engine
from app.models.users import User
from app.models.feature_suggestions import FeatureSuggestion, Vote
from app.core.security import get_password_hash


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """Create a test client"""
    def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    user = User(
        email="test@example.com",
        password=get_password_hash("testpassword"),
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_token(client, test_user):
    """Get auth token for test user"""
    response = client.post("/auth/signin", json={
        "email": "test@example.com",
        "password": "testpassword"
    })
    return response.json()["access_token"]


def test_create_feature_suggestion(client, auth_token):
    """Test creating a feature suggestion"""
    response = client.post(
        "/feature-suggestions/",
        json={
            "title": "Add export to CSV",
            "description": "Allow users to export entity list to CSV"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Add export to CSV"
    assert data["description"] == "Allow users to export entity list to CSV"
    assert data["upvotes"] == 0
    assert data["downvotes"] == 0
    assert data["total_votes"] == 0
    assert "created_by_label" in data


def test_create_duplicate_title_fails(client, auth_token, db_session):
    """Test that duplicate titles are rejected"""
    # Create first suggestion
    client.post(
        "/feature-suggestions/",
        json={"title": "Duplicate Title", "description": "First"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Try to create duplicate
    response = client.post(
        "/feature-suggestions/",
        json={"title": "Duplicate Title", "description": "Second"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()


def test_vote_on_suggestion(client, auth_token, db_session):
    """Test voting on a feature suggestion"""
    # Create suggestion
    create_response = client.post(
        "/feature-suggestions/",
        json={"title": "Test Suggestion", "description": "Test"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    suggestion_id = create_response.json()["id"]
    
    # Vote up
    vote_response = client.post(
        f"/feature-suggestions/{suggestion_id}/vote",
        json={"vote_type": "up"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert vote_response.status_code == 200
    data = vote_response.json()
    assert data["upvotes"] == 1
    assert data["downvotes"] == 0
    assert data["total_votes"] == 1
    
    # Vote down (should update existing vote)
    vote_response = client.post(
        f"/feature-suggestions/{suggestion_id}/vote",
        json={"vote_type": "down"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert vote_response.status_code == 200
    data = vote_response.json()
    assert data["upvotes"] == 0
    assert data["downvotes"] == 1
    assert data["total_votes"] == -1


def test_get_all_suggestions(client, auth_token, db_session):
    """Test getting all feature suggestions"""
    # Create multiple suggestions
    for i in range(3):
        client.post(
            "/feature-suggestions/",
            json={"title": f"Suggestion {i}", "description": f"Description {i}"},
            headers={"Authorization": f"Bearer {auth_token}"}
        )
    
    # Get all suggestions
    response = client.get(
        "/feature-suggestions/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert all("created_by_label" in item for item in data)
    assert all("upvotes" in item for item in data)
    assert all("downvotes" in item for item in data)


def test_delete_own_suggestion(client, auth_token, db_session):
    """Test deleting own suggestion"""
    # Create suggestion
    create_response = client.post(
        "/feature-suggestions/",
        json={"title": "To Delete", "description": "Will be deleted"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    suggestion_id = create_response.json()["id"]
    
    # Delete suggestion
    delete_response = client.delete(
        f"/feature-suggestions/{suggestion_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert delete_response.status_code == 204
    
    # Verify suggestion is deleted (soft delete)
    get_response = client.get(
        "/feature-suggestions/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    suggestion_ids = [s["id"] for s in get_response.json()]
    assert suggestion_id not in suggestion_ids


def test_cannot_delete_others_suggestion(client, auth_token, db_session):
    """Test that users cannot delete suggestions created by others"""
    # Create second user
    user2 = User(
        email="user2@example.com",
        password=get_password_hash("password"),
        is_active=True
    )
    db_session.add(user2)
    db_session.commit()
    
    # Create suggestion as user2
    suggestion = FeatureSuggestion(
        title="User2's Suggestion",
        description="Created by user2",
        created_by=user2.id
    )
    db_session.add(suggestion)
    db_session.commit()
    db_session.refresh(suggestion)
    
    # Try to delete as first user
    delete_response = client.delete(
        f"/feature-suggestions/{suggestion.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert delete_response.status_code == 403
    assert "only delete your own" in delete_response.json()["detail"].lower()


def test_anonymous_labels(client, auth_token, db_session):
    """Test that user labels are anonymized"""
    # Create suggestion
    create_response = client.post(
        "/feature-suggestions/",
        json={"title": "Test", "description": "Test"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    data = create_response.json()
    assert "created_by_label" in data
    # Label should be anonymized (e.g., "te**" for "test@example.com")
    assert data["created_by_label"].endswith("**")
    assert len(data["created_by_label"]) <= 5  # Should be short


def test_remove_vote(client, auth_token, db_session):
    """Test removing a vote"""
    # Create suggestion
    create_response = client.post(
        "/feature-suggestions/",
        json={"title": "Test", "description": "Test"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    suggestion_id = create_response.json()["id"]
    
    # Vote up
    client.post(
        f"/feature-suggestions/{suggestion_id}/vote",
        json={"vote_type": "up"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Remove vote
    remove_response = client.delete(
        f"/feature-suggestions/{suggestion_id}/vote",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert remove_response.status_code == 204
    
    # Verify vote count is back to 0
    get_response = client.get(
        "/feature-suggestions/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    suggestion = next(s for s in get_response.json() if s["id"] == suggestion_id)
    assert suggestion["upvotes"] == 0
    assert suggestion["downvotes"] == 0
    assert suggestion["total_votes"] == 0

