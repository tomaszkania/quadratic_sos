"""Exact integral lengths of sums of squares in real quadratic orders."""

from quadratic_sos.enumeration import is_representable
from quadratic_sos.experiments import (
    ExactLengthBenchmarkRow,
    benchmark_exact_length,
    search_profile,
    validation_sweep,
)
from quadratic_sos.length import decomposition, exact_length, verify_decomposition
from quadratic_sos.pythagoras import (
    PythagorasCertificate,
    pythagoras_certificate,
    pythagoras_element,
    pythagoras_number,
)
from quadratic_sos.ring import QuadraticInteger, RealQuadraticOrder

__version__ = "1.3.1"

__all__ = [
    "__version__",
    "QuadraticInteger",
    "RealQuadraticOrder",
    "ExactLengthBenchmarkRow",
    "PythagorasCertificate",
    "benchmark_exact_length",
    "decomposition",
    "exact_length",
    "is_representable",
    "pythagoras_certificate",
    "pythagoras_element",
    "pythagoras_number",
    "search_profile",
    "validation_sweep",
    "verify_decomposition",
]
