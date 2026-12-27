import hashlib
import hmac
import secrets
from datetime import datetime, timedelta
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
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(payload: RegisterRequest):
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM users WHERE email = ?", (payload.email.lower(),)
    ).fetchone()
    if existing:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered",
        )

    pw_hash = hash_password(payload.password)
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
        (payload.name.strip(), payload.email.lower(), pw_hash, payload.role),
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    return {
        "message": "User registered successfully",
        "user": {
            "id": user_id,
            "name": payload.name.strip(),
            "email": payload.email.lower(),
            "role": payload.role,
        },
    }
class LoginRequest(BaseModel):
    email: str = Field(..., json_schema_extra={"example": "vishnu@clinic.com"})
    password: str = Field(..., min_length=6, json_schema_extra={"example": "secret123"})
# --- Use Case 2: User Login (Part 2: Sessions Table) ---

def _ensure_sessions_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            expires_at TEXT NOT NULL
        )
    """)
    conn.commit()
# --- Use Case 2: User Login (Part 3: Endpoint) ---

@router.post("/login")
def login_user(payload: LoginRequest):
    conn = get_db()
    _ensure_sessions_table(conn)

    # Check if user exists
    user = conn.execute(
        "SELECT id, name, email, password_hash, role FROM users WHERE email = ?",
        (payload.email.lower().strip(),),
    ).fetchone()

    if not user or hash_password(payload.password) != user["password_hash"]:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Generate session token (valid for 24 hours)
    token = secrets.token_hex(32)
    expires_at = (datetime.utcnow() + timedelta(hours=24)).isoformat()

    conn.execute(
        "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
        (user["id"], token, expires_at),
    )
    conn.commit()
    conn.close()

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "expires_at": expires_at,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
        },
    }
