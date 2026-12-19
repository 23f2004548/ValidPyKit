"""Validate named function arguments before running a function."""
from functools import wraps
from inspect import signature, iscoroutinefunction
from typing import Callable, ParamSpec, TypeVar
from .schema import Schema

P = ParamSpec("P")
T = TypeVar("T")

def validate_argument(schema: Schema, argument: str = "data") -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Validate one mapping argument for synchronous or asynchronous functions."""
    def decorate(func: Callable[P, T]) -> Callable[P, T]:
        sig = signature(func)
        if argument not in sig.parameters:
            raise ValueError(f"No parameter named {argument!r}")

        def check(*args: P.args, **kwargs: P.kwargs) -> None:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            schema.validate(bound.arguments[argument]).raise_for_errors()

        if iscoroutinefunction(func):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                check(*args, **kwargs)
                return await func(*args, **kwargs)
            return async_wrapper

        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            check(*args, **kwargs)
            return func(*args, **kwargs)
        return wrapper
    return decorate
