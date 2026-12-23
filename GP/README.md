# A reference calculation in PARI/GP

The Python driver `scripts/compare_pari.py` loads `trace_search.gp` through CyPari2.
It supplies the inputs and checks the answers. See `data/pari_comparison.json`
in the Python source tree for expected decisions and vector counts. The code
in this directory is distributed under the same MIT licence as the package.

For a small positive target in the integral basis, `trace_search(D, c, a, flag)`
takes a radicand, a vector of coefficient pairs, a target pair and a PARI
enumeration flag. It returns a success bit, the number of columns returned by
`qfminim` and the first matching coordinate vector (empty on failure). The GP
code assumes valid positive inputs and is intended for the supplied comparisons.
The optional flag defaults to zero. Even the slower flag 2 involves floating
point internally. The search stores all short vectors up to simultaneous sign.
Only use small examples. The core library needs no PARI installation.
