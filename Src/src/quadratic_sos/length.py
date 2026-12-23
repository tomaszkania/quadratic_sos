"""Exact integral length computation and decomposition recovery.

The main function :func:`exact_length` computes
``ell_D(alpha) in {1, 2, 3, 4, 5, None}``, where ``None`` represents
non-representability. The function :func:`decomposition` additionally returns
an explicit minimal sum-of-squares decomposition.
"""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, Set, Tuple
import warnings

from quadratic_sos.enumeration import is_representable, relevant_squares_with_roots
from quadratic_sos.ring import RealQuadraticOrder
from ._inputs import require_pair, require_pairs
from ._stream import four_squares, three_squares

Pair = Tuple[int, int]
ZERO: Pair = (0, 0)


def exact_length(
    order: RealQuadraticOrder,
    alpha: Pair,
    *,
    balance: bool = True,
    method: Literal["hash", "stream"] = "hash",
) -> Optional[int]:
    """Compute the exact integral length ``ell_D(alpha)`` for nonzero ``alpha``.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient maximal order.
    alpha : tuple[int, int]
        Nonzero coefficient pair ``(a, b)`` representing ``a + b*omega_D``.
    balance : bool, default=True
        Search a balanced unit-square multiple before rescaling any roots.
    method : {"hash", "stream"}, default="hash"
        Store pair sums explicitly or use linear-space complement searches.
        The latter may incur extra heap operations for four or five squares.

    Returns
    -------
    int or None
        The minimal number of squares, or ``None`` when ``alpha`` is not
        representable. When ``balance`` is ``True`` (the default), the search
        is first carried out on a balanced unit-square multiple of ``alpha``.

    Raises
    ------
    ValueError
        If ``alpha`` is zero or the requested method is unknown.
    """
    if method not in ("hash", "stream"):
        raise ValueError("method must be 'hash' or 'stream'")
    alpha = require_pair(alpha, "alpha")
    if alpha == ZERO:
        raise ValueError("exact_length is defined only for nonzero elements of O_D")
    if not is_representable(order, alpha):
        return None

    p = order.pythagoras_number()
    beta, _ = order.balance_by_pell_unit(alpha) if balance else (alpha, order.one)
    S = list(relevant_squares_with_roots(order, beta))
    Hs: Set[Pair] = set(S)

    if beta in Hs:
        return 1

    for s in S:
        diff = order.sub(beta, s)
        if diff in Hs:
            return 2

    if p == 3:
        return 3

    if method == "stream":
        if three_squares(order, beta, S, Hs) is not None:
            return 3
        if p == 4 or four_squares(order, beta, sorted(S)) is not None:
            return 4
        return 5

    T2 = _pair_sum_set(order, S)

    for s in S:
        diff = order.sub(beta, s)
        if diff in T2:
            return 3

    if p == 4:
        return 4

    for t in T2:
        diff = order.sub(beta, t)
        if diff in T2:
            return 4

    return 5


def decomposition(
    order: RealQuadraticOrder,
    alpha: Pair,
    *,
    balance: bool = True,
    method: Literal["hash", "stream"] = "hash",
) -> Optional[List[Pair]]:
    """Return a minimal sum-of-squares decomposition of nonzero ``alpha``.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient maximal order.
    alpha : tuple[int, int]
        Nonzero target element in coefficient form.
    balance : bool, default=True
        Search a balanced unit-square multiple before rescaling any roots.
    method : {"hash", "stream"}, default="hash"
        Store pair sums explicitly or use linear-space complement searches.
        The latter may incur extra heap operations for four or five squares.

    Returns
    -------
    list[tuple[int, int]] or None
        A list ``[x_1, ..., x_k]`` of square roots with
        ``alpha = x_1^2 + ... + x_k^2`` and ``k = ell_D(alpha)``, or ``None``
        when ``alpha`` is not representable. When ``balance`` is ``True``
        (the default), decomposition recovery proceeds from a balanced
        unit-square multiple of ``alpha`` and rescales the roots back.

    Raises
    ------
    ValueError
        If ``alpha`` is zero or the requested method is unknown.
    """
    if method not in ("hash", "stream"):
        raise ValueError("method must be 'hash' or 'stream'")
    alpha = require_pair(alpha, "alpha")
    if alpha == ZERO:
        raise ValueError("decomposition is defined only for nonzero elements of O_D")
    if not is_representable(order, alpha):
        return None

    p = order.pythagoras_number()
    beta, backscale = order.balance_by_pell_unit(alpha) if balance else (alpha, order.one)
    sq_to_root = relevant_squares_with_roots(order, beta)
    S_list = sorted(sq_to_root)
    Hs: Set[Pair] = set(S_list)

    def _root(square: Pair) -> Pair:
        """Recover the chosen root of a square value."""
        return sq_to_root[square]

    def _rescale(roots: List[Pair]) -> List[Pair]:
        """Transport the roots to the original target."""
        return [order.mul(backscale, root) for root in roots]

    if beta in Hs:
        return _rescale([_root(beta)])

    for s in S_list:
        diff = order.sub(beta, s)
        if diff in Hs:
            return _rescale([_root(s), _root(diff)])

    if method == "stream":
        triple = three_squares(order, beta, S_list, Hs)
        if triple is not None:
            return _rescale([_root(value) for value in triple])
        if p >= 4:
            quadruple = four_squares(order, beta, S_list)
            if quadruple is not None:
                return _rescale([_root(value) for value in quadruple])
        if p == 5:
            for s in sorted(S_list, key=order.trace, reverse=True):
                quadruple = four_squares(order, order.sub(beta, s), S_list)
                if quadruple is not None:
                    return _rescale([_root(value) for value in (s, *quadruple)])
        raise RuntimeError("No decomposition within the Pythagoras bound")

    T2_witness = _pair_sum_witness(order, S_list)

    for s in S_list:
        diff = order.sub(beta, s)
        if diff in T2_witness:
            w1, w2 = T2_witness[diff]
            return _rescale([_root(s), _root(w1), _root(w2)])

    if p == 3:
        raise RuntimeError("Unreachable: representable element in a ternary case without a 3-square decomposition")

    for t, (w1, w2) in T2_witness.items():
        diff = order.sub(beta, t)
        if diff in T2_witness:
            w3, w4 = T2_witness[diff]
            return _rescale([_root(w1), _root(w2), _root(w3), _root(w4)])

    if p == 4:
        raise RuntimeError("Unreachable: representable element in a quaternary case without a 4-square decomposition")

    for s in sorted(S_list, key=lambda square: (order.trace(square), square[0], square[1]), reverse=True):
        rem = order.sub(beta, s)
        for t, (w1, w2) in T2_witness.items():
            diff = order.sub(rem, t)
            if diff in T2_witness:
                w3, w4 = T2_witness[diff]
                return _rescale([_root(s), _root(w1), _root(w2), _root(w3), _root(w4)])

    raise RuntimeError("Representable element but no 5-square decomposition found")



def verify_decomposition(order: RealQuadraticOrder, alpha: Pair, roots: List[Pair]) -> bool:
    """Verify an integral sum-of-squares certificate exactly.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient maximal order.
    alpha : tuple[int, int]
        Claimed target.
    roots : list[tuple[int, int]]
        Proposed roots.

    Returns
    -------
    bool
        ``True`` exactly when the input coordinates are integral and ``alpha``
        equals the sum of the listed squares. Invalid coordinates return
        ``False``. This checks the identity, not minimality of the length.
    """
    try:
        alpha = require_pair(alpha, "alpha")
        checked_roots = require_pairs(roots, "root")
    except (TypeError, ValueError):
        return False
    total = ZERO
    for root in checked_roots:
        total = order.add(total, order.sqr(root))
    return total == alpha


def _pair_sum_set(order: RealQuadraticOrder, squares: List[Pair]) -> Set[Pair]:
    """Return the unordered pair-sum set ``{s_i + s_j}``.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient maximal order.
    squares : list[tuple[int, int]]
        List of relevant squares.

    Returns
    -------
    set[tuple[int, int]]
        Distinct sums of two elements of ``squares``.

    Warns
    -----
    RuntimeWarning
        When the explicit ``T_2`` construction is likely to require substantial
        quadratic memory. In that regime the streamed method may be preferable.
    """
    if len(squares) > 5000:
        warnings.warn(
            "Building T2 explicitly uses O(M^2) memory; for very large search sets use method='stream' to limit memory.",
            RuntimeWarning,
            stacklevel=2,
        )
    result: Set[Pair] = set()
    for index, s1 in enumerate(squares):
        for s2 in squares[index:]:
            result.add(order.add(s1, s2))
    return result


def _pair_sum_witness(order: RealQuadraticOrder, squares: List[Pair]) -> Dict[Pair, Tuple[Pair, Pair]]:
    """Return one witness pair for every unordered pair sum.

    Parameters
    ----------
    order : RealQuadraticOrder
        Ambient maximal order.
    squares : list[tuple[int, int]]
        List of relevant squares.

    Returns
    -------
    dict[tuple[int, int], tuple[tuple[int, int], tuple[int, int]]]
        Dictionary mapping each pair sum to one witness pair.

    Warns
    -----
    RuntimeWarning
        When the explicit witness dictionary is likely to require substantial
        quadratic memory.
    """
    if len(squares) > 5000:
        warnings.warn(
            "Building T2 witnesses explicitly uses O(M^2) memory; for very large search sets use method='stream' to limit memory.",
            RuntimeWarning,
            stacklevel=2,
        )
    witnesses: Dict[Pair, Tuple[Pair, Pair]] = {}
    for index, s1 in enumerate(squares):
        for s2 in squares[index:]:
            t = order.add(s1, s2)
            witnesses.setdefault(t, (s1, s2))
    return witnesses
