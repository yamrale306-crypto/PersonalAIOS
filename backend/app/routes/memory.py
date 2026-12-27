"""Personal AI OS - Memory Routes"""

from fastapi import APIRouter, HTTPException, Body
from app.database import fetch_one, fetch_all, execute

router = APIRouter(tags=["memory"])