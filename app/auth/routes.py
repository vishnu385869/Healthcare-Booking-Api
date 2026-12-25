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
