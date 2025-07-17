from fastapi import HTTPException, Request, Depends
from utils.auth import decode_access_token

async def get_current_agent(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = auth_header.split(" ")[1]
    payload = await decode_access_token(token)
    if not payload or payload.get("role") != "agent":
        raise HTTPException(status_code=403, detail="Agent privileges required")
    return payload
