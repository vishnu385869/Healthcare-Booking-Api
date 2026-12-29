mport sqlite3
from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter(prefix="/records", tags=["Medical Records & Billing"])
DB_PATH = "healthcare.db"


