"""Regressions for exact input and independently enumerated representations."""
from __future__ import annotations
from fractions import Fraction
from decimal import Decimal
import pytest
import reference_oracle as ref
from quadratic_sos import RealQuadraticOrder, exact_length, decomposition, verify_decomposition


class IndexInteger:
    """Small integer-index object to test non-builtin exact integer support."""
    def __init__(self, value: int) -> None:
        self.value=value
    def __index__(self) -> int:
        return self.value


@pytest.mark.parametrize("bad",[True,5.0,Fraction(5),Decimal(5),"5",None])
def test_radicand_must_be_exact_integer(bad: object) -> None:
    with pytest.raises(TypeError):
        RealQuadraticOrder(bad)


def test_index_protocol_normalises_radicand() -> None:
    order=RealQuadraticOrder(IndexInteger(5))
    assert order.D==5 and type(order.D) is int


@pytest.mark.parametrize("bad",[True,1.0,0.6,Fraction(1),Decimal(1),"1",None])
def test_solver_rejects_nonintegral_coordinates(bad: object) -> None:
    order=RealQuadraticOrder(5)
    with pytest.raises(TypeError):
        exact_length(order,(bad,0))


def test_certificate_requires_integral_roots() -> None:
    order=RealQuadraticOrder(5)
    assert not verify_decomposition(order,(1,0),[(0.6,0),(0.8,0)])
    assert not verify_decomposition(order,(1,0),[(1.0,0)])
    assert not verify_decomposition(order,(1,0),[(True,0)])
    assert not verify_decomposition(order,(1,0),[(1,0,0)])
    assert verify_decomposition(order,(1,0),[(IndexInteger(1),IndexInteger(0))])


def test_list_pairs_are_normalised() -> None:
    order=RealQuadraticOrder(5)
    assert exact_length(order,[1,0])==1
    with pytest.raises(ValueError):
        exact_length(order,[0,0])


@pytest.mark.parametrize("D",[5,6,10,13,21])
def test_independent_integer_reference(D: int) -> None:
    order=RealQuadraticOrder(D)
    for alpha in ref.targets(D,8):
        expected=ref.length(D,alpha)
        assert exact_length(order,alpha)==expected
        roots=decomposition(order,alpha)
        assert roots is None if expected is None else ref.verify(D,[(1,0)]*len(roots),alpha,roots)


def test_cli_invalid_radicand_is_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    from quadratic_sos.cli import main
    with pytest.raises(SystemExit) as error:
        main(["length", "--D", "12", "--alpha", "1,0"])
    assert error.value.code == 2
    diagnostic = capsys.readouterr().err
    assert "not squarefree" in diagnostic
    assert "Traceback" not in diagnostic


def test_ordered_coordinate_and_certificate_containers() -> None:
    """Reject spurious certificates obtained by iterating over keys or sets."""
    order = RealQuadraticOrder(10)
    for bad in ({1: "not a coordinate", 0: None}, {0, 1}, frozenset((0, 1)), bytearray([1, 0])):
        with pytest.raises(TypeError):
            exact_length(order, bad)
        assert not verify_decomposition(order, (1, 0), [bad])
    for collection in ({(1, 0): "not a root"}, {(1, 0)}):
        assert not verify_decomposition(order, (1, 0), collection)
    assert verify_decomposition(order, (1, 0), [[1, 0]])


def test_portable_windows_launcher() -> None:
    """Check the batch entry point and run it from outside the package on Windows."""
    import os
    from pathlib import Path
    import subprocess
    import sys

    base = Path(__file__).resolve().parents[1]
    command = base / "run_tests.bat"
    assert '"scripts\\run_all_checks.py" %*' in command.read_text(encoding="ascii")
    if os.name == "nt":
        run = subprocess.run(
            [os.environ["COMSPEC"], "/d", "/c", str(command), "--help"],
            cwd=base.parent, env={**os.environ, "PYTHON": sys.executable},
            check=True, capture_output=True, text=True, timeout=60,
        )
        assert "--output-dir" in run.stdout
