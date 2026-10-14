"""Regression tests for exact arithmetic and release-level input contracts."""
from __future__ import annotations

from fractions import Fraction
from itertools import product

import pytest
from quadratic_sos import RealQuadraticOrder

Pair = tuple[int, int]


def _rational_coordinates(D: int, x: Pair) -> tuple[Fraction, Fraction]:
    """Convert an integral-basis pair to rational square-root coordinates.

    Returns
    -------
    tuple[Fraction, Fraction]
        Coefficients p, q in p + q sqrt(D).
    """
    a, b = x
    return (Fraction(2 * a + b, 2), Fraction(b, 2)) if D % 4 == 1 else (Fraction(a), Fraction(b))


def _sign(D: int, p: Fraction, q: Fraction) -> int:
    """Decide a quadratic surd sign independently of the package.

    Returns
    -------
    int
        Minus one, zero or one, without floating-point arithmetic.
    """
    if q == 0:
        return (p > 0) - (p < 0)
    if p == 0 or (p > 0) == (q > 0):
        return 1 if q > 0 else -1
    comparison = p * p - D * q * q
    return ((comparison > 0) - (comparison < 0)) * (1 if p > 0 else -1)


@pytest.mark.parametrize("D", [2, 3, 5, 6, 10, 13, 21])
def test_ring_against_rational_coordinates(D: int) -> None:
    """Check arithmetic and order against independent rational coordinates.

    Parameters
    ----------
    D : int
        Squarefree test radicand.
    """
    order = RealQuadraticOrder(D)
    samples = list(product(range(-3, 4), repeat=2))
    for x in samples:
        p, q = _rational_coordinates(D, x)
        assert order.trace(x) == 2 * p
        assert order.norm(x) == p * p - D * q * q
        expected_sign = _sign(D, p, q)
        assert order._sigma1_sign(x) == expected_sign
        assert order.is_totally_positive(x) == (expected_sign > 0 and _sign(D, p, -q) > 0)
        for y in samples[::7]:
            r, t = _rational_coordinates(D, y)
            assert _rational_coordinates(D, order.mul(x, y)) == (p * r + D * q * t, p * t + q * r)


@pytest.mark.parametrize("D", [1, 4, 8, 12, 18, 45])
def test_non_squarefree_and_trivial_domains_rejected(D: int) -> None:
    """Reject radicands outside the mathematical domain.

    Parameters
    ----------
    D : int
        Invalid radicand.
    """
    with pytest.raises(ValueError):
        RealQuadraticOrder(D)


def test_constructive_search_enumerates_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """Minimal recovery reuses the root map instead of enumerating twice.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Test-local wrapper installation.
    """
    import quadratic_sos.length as implementation
    calls = 0
    original = implementation.relevant_squares_with_roots
    def counted(order: RealQuadraticOrder, alpha: Pair) -> dict[Pair, Pair]:
        """Count root-map builds and delegate to the actual enumeration."""
        nonlocal calls
        calls += 1
        return original(order, alpha)
    monkeypatch.setattr(implementation, "relevant_squares_with_roots", counted)
    order = RealQuadraticOrder(10)
    roots = implementation.decomposition(order, (18, 2))
    assert roots is not None and len(roots) == 5
    assert implementation.verify_decomposition(order, (18, 2), roots)
    assert calls == 1


def test_zero_length_contract_and_nonrepresentability() -> None:
    """Distinguish excluded zero input from a nonrepresentable nonzero target."""
    from quadratic_sos import is_representable, exact_length, decomposition
    order = RealQuadraticOrder(10)
    assert not is_representable(order, (0, 0))
    for function in [exact_length, decomposition]:
        with pytest.raises(ValueError):
            function(order, (0, 0))
        assert function(order, (4, 1)) is None


def test_exact_length_needs_no_ordering_of_square_values(monkeypatch: pytest.MonkeyPatch) -> None:
    """Decision uses the linear-time root map, not the sorted public utility.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Test-local wrapper installation.
    """
    import quadratic_sos.length as implementation
    original = implementation.relevant_squares_with_roots
    def reversed_map(order: RealQuadraticOrder, alpha: Pair) -> dict[Pair, Pair]:
        """Reverse insertion order without changing the mathematical set."""
        return dict(reversed(list(original(order, alpha).items())))
    monkeypatch.setattr(implementation, "relevant_squares_with_roots", reversed_map)
    order = RealQuadraticOrder(10)
    assert implementation.exact_length(order, (18, 2)) == 5
