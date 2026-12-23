"""Cross-check linear-space decisions, root recovery and stream invariants."""

from __future__ import annotations

import json
from itertools import combinations_with_replacement

import pytest

import quadratic_sos.length as solver
import reference_oracle as ref
from quadratic_sos import RealQuadraticOrder, decomposition, exact_length, search_profile
from quadratic_sos._stream import four_squares, pair_stream
from quadratic_sos.cli import main
from quadratic_sos.ring import Pair
from quadratic_sos.tables import enumerate_totally_positive


@pytest.mark.parametrize("complement", [None, (5, -4)])
def test_stream_order_and_multiplicity(complement: Pair | None) -> None:
    """Compare every heap entry with direct generation, including ties."""
    order = RealQuadraticOrder(13)
    squares = sorted({order.sqr(x) for x in [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (1, -2)]})
    stream = list(pair_stream(order, squares, complement))
    expected = []
    for x, y in combinations_with_replacement(squares, 2):
        value = order.add(x, y)
        key = value if complement is None else order.sub(complement, value)
        expected.append((key, x, y))
    assert stream == sorted(expected)
    assert len({key for key, _, _ in stream}) < len(stream)


def test_four_squares_all_sums_and_negative_cases() -> None:
    """Exercise ties, reuse of one index, negative coordinates and missing targets."""
    order = RealQuadraticOrder(5)
    squares = sorted({order.sqr(x) for x in [(0, 0), (1, 0), (2, -1), (-1, 1), (0, 2)]})
    totals = {
        (sum(x[0] for x in values), sum(x[1] for x in values))
        for values in combinations_with_replacement(squares, 4)
    }
    for target in totals | {(-1, 0), (0, 1), (1000, 0)}:
        answer = four_squares(order, target, squares)
        assert (answer is not None) == (target in totals)
        if answer is not None:
            assert all(value in squares for value in answer)
            assert (sum(x[0] for x in answer), sum(x[1] for x in answer)) == target


@pytest.mark.parametrize(
    ("D", "target"),
    [(2, (6, 2)), (5, (3, 1)), (6, (10, 2)), (7, (11, 2)), (10, (4, 1)),
     (10, (18, 2)), (13, (10, 4)), (17, (11, 0)), (17, (15, 0)), (29, (14, 1))],
)
def test_without_pair_tables(D: int, target: Pair, monkeypatch: pytest.MonkeyPatch) -> None:
    """Match the independent sumset calculation even when pair tables are disabled."""
    def forbidden(*args: object) -> None:
        """Reject a call to a quadratic-space constructor."""
        pytest.fail("A pair table was allocated in stream mode")

    monkeypatch.setattr(solver, "_pair_sum_set", forbidden)
    monkeypatch.setattr(solver, "_pair_sum_witness", forbidden)
    expected = ref.length(D, target)
    order = RealQuadraticOrder(D)
    for alpha in (target, order.mul(target, order.pow(order.pell_unit, 6))):
        assert exact_length(order, alpha, method="stream") == expected
        roots = decomposition(order, alpha, method="stream")
        if expected is None:
            assert roots is None
        else:
            assert roots is not None and len(roots) == expected
            assert ref.verify(D, [(1, 0)] * expected, alpha, roots)


def test_unknown_method_rejected_before_shortcuts() -> None:
    """An invalid method is a usage error, including for non-representable targets."""
    for solve in (exact_length, decomposition):
        with pytest.raises(ValueError, match="method"):
            solve(RealQuadraticOrder(10), (4, 1), method="typo")


def test_stream_cli(capsys: pytest.CaptureFixture[str]) -> None:
    """Use the installed command's parser and verify the returned root list."""
    assert main(["decompose", "--D", "10", "--alpha", "18,2", "--method", "stream"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["length"] == 5 and data["certified"]
    assert ref.verify(10, [(1, 0)] * 5, (18, 2), data["roots"])


def test_experiment_input_guards() -> None:
    """Apply the same coordinate checks even when optional balancing is off."""
    order = RealQuadraticOrder(5)
    with pytest.raises(TypeError):
        search_profile(order, (True, 1), balance=False)
    with pytest.raises(ValueError):
        search_profile(order, (0, 0))
    with pytest.raises(ValueError):
        enumerate_totally_positive(order, -1)
