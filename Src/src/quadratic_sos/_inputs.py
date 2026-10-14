"""Runtime validation for exact integral inputs.

Only the integer-index protocol is accepted. In particular, floats, booleans
and rational objects are not silently rounded or coerced to integers.
"""
from __future__ import annotations

from operator import index
from typing import Sequence

Pair = tuple[int, int]


def require_integer(value: object, name: str = "value") -> int:
    """Return an exact integer supplied through the integer-index protocol.

    Parameters
    ----------
    value : object
        Value to validate. Integer-like objects implementing ``__index__``
        are supported; booleans are deliberately excluded.
    name : str, default="value"
        Parameter name used in error messages.

    Returns
    -------
    int
        The normalised arbitrary-precision integer.

    Raises
    ------
    TypeError
        If the value is not an exact integer input.
    """
    if isinstance(value, bool):
        raise TypeError(f"{name} must be an integer, not a boolean")
    try:
        return index(value)
    except TypeError as exc:
        raise TypeError(f"{name} must be an exact integer") from exc


def require_pair(value: Sequence[object], name: str = "value") -> Pair:
    """Validate and normalise a two-coordinate integral element.

    Parameters
    ----------
    value : sequence of object
        Two exact integer coordinates in the specified integral basis.
    name : str, default="value"
        Parameter name used in error messages.

    Returns
    -------
    tuple[int, int]
        A hashable pair of built-in arbitrary-precision integers.

    Raises
    ------
    TypeError
        If the argument is not a pair of exact integers.
    """
    if isinstance(value, (str, bytes)):
        raise TypeError(f"{name} must be a pair of exact integers")
    try:
        if len(value) != 2:
            raise TypeError(f"{name} must have exactly two coordinates")
        a, b = value
    except (TypeError, ValueError) as exc:
        raise TypeError(f"{name} must be a pair of exact integers") from exc
    return (require_integer(a, f"{name}[0]"), require_integer(b, f"{name}[1]"))
