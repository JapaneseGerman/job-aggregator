import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import app
from database import Base, get_db

# Тестовая база данных
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)

def test_get_jobs(client):
    """Тест получения списка вакансий"""
    response = client.get("/api/jobs")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_add_favorite(client):
    """Тест добавления в избранное"""
    # Сначала нужно создать вакансию в тестовой БД
    from models import Job
    db = TestingSessionLocal()
    job = Job(
        title="Test Job",
        company="Test Company",
        location="Tokyo",
        salary="¥5,000,000",
        description="Test description",
        url="https://test.com",
        source="Test"
    )
    db.add(job)
    db.commit()
    job_id = job.id
    db.close()
    
    response = client.post("/api/favorites", json={"job_id": job_id})
    assert response.status_code == 200
    assert "Added" in response.json()["message"]

def test_get_favorites(client):
    """Тест получения избранного"""
    response = client.get("/api/favorites")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_health_check(client):
    """Тест health check"""
    response = client.get("/health")
    assert response.status_code == 200