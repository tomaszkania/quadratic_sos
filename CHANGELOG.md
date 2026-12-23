# Changelog

## 1.3.1

- Reject mappings and sets in place of ordered coordinate pairs and certificates.
- Repair the Windows launcher and test its help command on Windows.
- Add a non-interactive check of the deterministic outputs, including the optional PARI/GP comparison.
- Expand the manual and document the distinction between the 1.3.0 timing samples and new runs.

## 1.3.0

- Added `method="stream"` to `exact_length` and `decomposition` and `--method stream` to the corresponding command-line operations. The default `hash` method remains available.
- Added tests for repeated pair sums, negative coordinates, large unit powers and root recovery without a pair-sum table. The independent audit checks both methods with balancing enabled and disabled.
- Added a comparison of elapsed time and peak Python allocations on twelve inputs requiring three, four or five squares.
- Added an optional PARI/GP comparison and a notebook runner that writes a separate executed copy.

## 1.2.1

- Included exact input checks, independent coefficient-box validation and model examples with expected outputs.
