import hashlib
import hmac
import secrets
import sqlite3
from typing import Literal, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter(prefix="/auth", tags=["Authentication"])

DB_PATH = "healthcare.db"
SECRET_SALT = "healthcare_api_salt_2026"
def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'patient',
            token TEXT
        )
        """
    )
    conn.commit()
    return conn
def hash_password(password: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), SECRET_SALT.encode("utf-8"), 100_000
    ).hex()
class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, example="Vishnu Reddy")
    email: str = Field(..., example="vishnu@clinic.com")
    password: str = Field(..., min_length=6, example="secret123")
    role: Literal["patient", "doctor", "admin"] = "patient"    
