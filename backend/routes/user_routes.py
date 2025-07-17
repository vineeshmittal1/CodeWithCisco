from fastapi import APIRouter, Depends, HTTPException
from schemas.user_schema import UserRegister, UserLogin
from services.user_service import UserService
from typing import Any
from deps import get_db

router = APIRouter()

@router.post("/register")
async def register_user(user: UserRegister, db: Any = Depends(get_db)):
    user_dict = user.dict()
    service = UserService(db)
    result = await service.register_user(user_dict)
    return {"id": str(result.inserted_id)}

@router.post("/login")
async def login_user(login: UserLogin, db: Any = Depends(get_db)):
    service = UserService(db)
    user = await service.find_by_email(login.email)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    from utils.auth import verify_password, create_access_token
    if not await verify_password(login.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = await create_access_token({"user_id": str(user["_id"]), "role": "user"})
    return {"access_token": token}
