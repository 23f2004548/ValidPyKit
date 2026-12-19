"""FastAPI dependency that validates and returns a JSON object."""
from typing import Callable
from ..schema import Schema
from .._json import loads

def json_body(schema: Schema) -> Callable:
    """Build an async dependency, imported only when FastAPI is needed."""
    from fastapi import HTTPException, Request

    async def dependency(request: Request) -> dict:
        try:
            data = loads(await request.body())
        except (ValueError, RecursionError):
            raise HTTPException(status_code=422, detail={"$": ["Invalid JSON"]}) from None
        result = schema.validate(data)
        if not result.valid:
            raise HTTPException(status_code=422, detail=result.errors)
        return data
    return dependency
