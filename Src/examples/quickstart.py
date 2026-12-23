"""Minimal exact-length and certificate example."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from quadratic_sos import RealQuadraticOrder, decomposition, exact_length, verify_decomposition

order = RealQuadraticOrder(10)
alpha = (18, 2)
roots = decomposition(order, alpha)
assert roots is not None
assert exact_length(order, alpha) == len(roots) == 5
assert verify_decomposition(order, alpha, roots)
print(roots)
