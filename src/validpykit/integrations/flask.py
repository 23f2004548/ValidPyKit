"""Flask JSON body validation."""
from functools import wraps
from typing import Callable
from ..schema import Schema
from .._json import loads

def validate_json(schema: Schema) -> Callable:
    """Reject invalid JSON bodies with a 422 response before running a view."""
    from flask import jsonify, request
    def decorate(view: Callable) -> Callable:
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not request.is_json:
                return jsonify(errors={"$": ["Expected JSON content type"]}), 422
            try:
                data = loads(request.get_data())
            except (ValueError, RecursionError):
                return jsonify(errors={"$": ["Invalid JSON"]}), 422
            result = schema.validate(data)
            if not result.valid:
                return jsonify(errors=result.errors), 422
            return view(*args, **kwargs)
        return wrapper
    return decorate
