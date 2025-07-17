from fastapi import APIRouter, HTTPException, Depends
from utils.auth import admin_login
from pydantic import BaseModel, EmailStr
from deps import get_db
from typing import Any

router = APIRouter()

class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/admin/login")
async def admin_login_route(data: AdminLoginRequest):
    token = await admin_login(data.email, data.password)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")
    return {"access_token": token}

@router.get("/health/db")
async def db_health(db: Any = Depends(get_db)):
    try:
        await db.command("ping")
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
