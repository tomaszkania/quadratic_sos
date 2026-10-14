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
