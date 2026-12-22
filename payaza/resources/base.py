"""
Base class for all Payaza API resources.
"""
from __future__ import annotations

import functools
import warnings
from typing import TYPE_CHECKING, Any, Callable, TypeVar

if TYPE_CHECKING:
    from payaza.client import Payaza

F = TypeVar("F", bound=Callable[..., Any])


def deprecated(reason: str) -> Callable[[F], F]:
    """
    Mark a method as deprecated.

    The method still works but emits a ``DeprecationWarning`` explaining why.
    Used for endpoints that Payaza no longer documents.
    """

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            warnings.warn(
                f"{func.__qualname__} is deprecated: {reason}",
                DeprecationWarning,
                stacklevel=2,
            )
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


class Resource:
    """Thin wrapper that holds a reference to the Payaza client."""

    def __init__(self, client: "Payaza") -> None:
        self._client = client
