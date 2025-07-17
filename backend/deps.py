from fastapi import Request
from typing import Any

def get_db(request: Request) -> Any:
    return request.app.state.db
