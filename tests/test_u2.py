import os
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.auth import routes as auth_routes

TEST_DB = "test_auth_u2.db"


@pytest.fixture(autouse=True)
def setup_test_db():
    auth_routes.DB_PATH = TEST_DB
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


app = FastAPI()
app.include_router(auth_routes.router)
client = TestClient(app)


def _register_sample_user():
    return client.post(
        "/auth/register",
        json={
            "name": "Vishnu Reddy",
            "email": "vishnu@clinic.com",
            "password": "secret123",
            "role": "patient",
        },
    )


def test_login_success():
    _register_sample_user()
    res = client.post(
        "/auth/login",
        json={"email": "vishnu@clinic.com", "password": "secret123"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["message"] == "Login successful"
    assert "access_token" in data
    assert data["user"]["email"] == "vishnu@clinic.com"


def test_login_wrong_password_fails():
    _register_sample_user()
    res = client.post(
        "/auth/login",
        json={"email": "vishnu@clinic.com", "password": "wrongpassword"},
    )
    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid email or password"


def test_login_unknown_email_fails():
    res = client.post(
        "/auth/login",
        json={"email": "nobody@clinic.com", "password": "secret123"},
    )
    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid email or password"
