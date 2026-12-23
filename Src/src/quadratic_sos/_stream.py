"""Linear-space sum tests on lexicographically sorted coefficient pairs."""

from __future__ import annotations

from collections.abc import Iterator
from heapq import heapify, heappop, heappush

from .ring import Pair, RealQuadraticOrder


def three_squares(
    order: RealQuadraticOrder,
    target: Pair,
    squares: list[Pair],
    members: set[Pair],
) -> tuple[Pair, Pair, Pair] | None:
    """Find three squares by testing one complement per unordered pair.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient order.
    target : tuple[int, int]
        Element to represent.
    squares : list
        Distinct square values in any order.
    members : set
        Hash set containing the same values.

    Returns
    -------
    tuple or None
        Three square values summing to the target, if possible.
    """
    for i, first in enumerate(squares):
        remainder = order.sub(target, first)
        for j in range(i, len(squares)):
            second = squares[j]
            third = order.sub(remainder, second)
            if third in members:
                return first, second, third
    return None


def pair_stream(
    order: RealQuadraticOrder,
    squares: list[Pair],
    complement: Pair | None = None,
) -> Iterator[tuple[Pair, Pair, Pair]]:
    """Merge triangular rows of pair sums in increasing key order.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient order.
    squares : list
        Distinct squares sorted by the lexicographic order of their coordinates.
    complement : tuple[int, int] or None
        If supplied, use this value minus the pair sum as the key.

    Yields
    ------
    tuple
        Key and both constituent squares, including all ties and diagonal pairs.
    """
    n = len(squares)
    step = 1 if complement is None else -1

    def entry(i: int, j: int) -> tuple[Pair, int, int]:
        """Associate a key with a pair of indices."""
        value = order.add(squares[i], squares[j])
        key = value if complement is None else order.sub(complement, value)
        return key, i, j

    heap = [entry(i, i if complement is None else n - 1) for i in range(n)]
    heapify(heap)
    while heap:
        key, i, j = heappop(heap)
        yield key, squares[i], squares[j]
        j += step
        if i <= j < n:
            heappush(heap, entry(i, j))


def four_squares(
    order: RealQuadraticOrder,
    target: Pair,
    squares: list[Pair],
) -> tuple[Pair, Pair, Pair, Pair] | None:
    """Intersect streamed pair sums with their complements.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient order.
    target : tuple[int, int]
        Element to represent.
    squares : list
        Distinct squares sorted by the lexicographic order of their coordinates.

    Returns
    -------
    tuple or None
        Four square values summing to the target, if possible.
    """
    sums = pair_stream(order, squares)
    complements = pair_stream(order, squares, target)
    left = next(sums, None)
    right = next(complements, None)
    while left is not None and right is not None:
        if left[0] < right[0]:
            left = next(sums, None)
        elif right[0] < left[0]:
            right = next(complements, None)
        else:
            return left[1], left[2], right[1], right[2]
    return None
