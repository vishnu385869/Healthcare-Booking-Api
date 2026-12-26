import os
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.auth import routes as auth_routes

TEST_DB = "test_auth_uc1.db"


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


def test_register_user_success():
    payload = {
        "name": "Vishnu Reddy",
        "email": "vishnu@clinic.com",
        "password": "password123",
        "role": "patient",
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["message"] == "User registered successfully"
    assert data["user"]["email"] == "vishnu@clinic.com"
    assert data["user"]["role"] == "patient"


def test_register_duplicate_email_fails():
    payload = {
        "name": "Vishnu Reddy",
        "email": "vishnu@clinic.com",
        "password": "password123",
        "role": "patient",
    }
    client.post("/auth/register", json=payload)
    dup_res = client.post("/auth/register", json=payload)
    assert dup_res.status_code == 400
    assert dup_res.json()["detail"] == "Email is already registered"
