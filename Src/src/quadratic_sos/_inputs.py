"""Runtime validation for exact integral inputs.

Only the integer-index protocol is accepted. In particular, floats, booleans
and rational objects are not silently rounded or coerced to integers.
"""
from __future__ import annotations

from collections.abc import Mapping, Set
from operator import index
from typing import Iterable, Sequence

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
    if isinstance(value, (str, bytes, bytearray, Mapping, Set)):
        raise TypeError(f"{name} must be a pair of exact integers")
    try:
        if len(value) != 2:
            raise TypeError(f"{name} must have exactly two coordinates")
        a, b = value
    except (TypeError, ValueError) as exc:
        raise TypeError(f"{name} must be a pair of exact integers") from exc
    return (require_integer(a, f"{name}[0]"), require_integer(b, f"{name}[1]"))


def require_pairs(values: Iterable[Sequence[object]], name: str) -> tuple[Pair, ...]:
    """Normalise an ordered collection of coordinate pairs.

    Parameters
    ----------
    values : iterable of sequences
        Ordered coordinate pairs. Mappings and sets are excluded at both levels.
    name : str
        Description of one entry for use in diagnostics.

    Returns
    -------
    tuple of pairs of int
        Coordinates in the order supplied.

    Raises
    ------
    TypeError
        If the container is unordered, a mapping or text, or an entry is invalid.
    """
    if isinstance(values, (str, bytes, bytearray, Mapping, Set)):
        raise TypeError(f"expected an ordered collection of {name} pairs")
    return tuple(require_pair(value, name) for value in values)
