"""Generate the article's table fragments from a measured software run.

The default input is Src/results. Reference data and article figures are updated
only when this publication tool is explicitly invoked, never by the test suite.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]


def read_rows(directory: Path, name: str) -> list[dict[str, str]]:
    """Read a UTF-8 tab-separated data file.

    Returns
    -------
    list[dict[str, str]]
        Rows keyed by the header names.
    """
    with (directory / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def math(value: str) -> str:
    """Format a mathematical value from a controlled generated table.

    Returns
    -------
    str
        Inline LaTeX mathematics.
    """
    return "$" + (r"\infty" if value in {"infty", "None"} else value.replace(" ", "")) + "$"


def tabular(specification: str, header: list[str], rows: Iterable[list[str]]) -> str:
    """Render a compact booktabs table.

    Returns
    -------
    str
        LaTeX tabular environment.
    """
    lines = [r"\begin{tabular}{@{}" + specification + r"@{}}", r"\toprule",
             " & ".join(header) + r" \\", r"\midrule"]
    lines += [" & ".join(row) + r" \\" for row in rows]
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)


def float_table(label: str, caption: str, body: str) -> str:
    """Wrap generated panels in a labelled table float.

    Returns
    -------
    str
        Complete table environment.
    """
    return (r"\begin{table}[tbp]" + "\n" + r"\centering\footnotesize" + "\n"
            + r"\setlength{\tabcolsep}{4pt}" + "\n" + body + "\n"
            + r"\caption{" + caption + "}\n" + r"\label{" + label + "}\n"
            + r"\end{table}" + "\n")


def generate_diagonal(data: Path) -> dict[str, str]:
    """Generate the diagonal article tables from benchmark TSV files.

    Returns
    -------
    dict[str, str]
        Table fragments indexed by stable labels.
    """
    tables: dict[str, str] = {}
    rows = read_rows(data, "benchmark_enumeration.tsv")
    body = tabular("rllrrrrrrr", [r"$D$", "$a$", r"$\alpha$", r"$|S_a|$", "Canonical", "Sharp", "Crude", "Row ms", "Sharp ms", "Crude ms"],
        [[r["D"], math(r["coeff"]), math(r["alpha"]), r["distinct_values"], r["row_candidates"], r["sharp_box_candidates"], r["crude_box_candidates"], r["row_ms"], r["sharp_box_ms"], r["crude_box_ms"]] for r in rows])
    tables["tab:enum"] = float_table("tab:enum", "Weighted enumeration: distinct values, canonical candidate counts and full enumeration times. Sharp and crude denote the corresponding canonical box baselines.", body)
    rows = read_rows(data, "benchmark_representability.tsv")
    body = tabular("rll", ["$D$", r"$\alpha$", "Diagonal coefficient list"],
                   [[r["D"], math(r["alpha"]), math(r["coeffs"])] for r in rows])
    body += "\n" + r"\par\medskip" + "\n"
    body += tabular("rllllrr", ["$D$", r"$\alpha$", "Order", r"$|S_{a_i}|$", "DP states", "Left", "Right"],
                    [[r["D"], math(r["alpha"]), math(r["internal_order"]), math(r["distinct_value_counts"]), math(r["dp_state_counts"]), r["mitm_left_states"], r["mitm_right_states"]] for r in rows])
    body += "\n" + r"\par\medskip" + "\n"
    body += tabular("rlrrrrr", ["$D$", r"$\alpha$", "Pre ms", "DP comb.", "DP total", "MITM comb.", "MITM total"],
                    [[r["D"], math(r["alpha"])] + [r[k] for k in ("preprocessing_ms", "dp_combination_ms", "dp_total_ms", "mitm_combination_ms", "mitm_total_ms")] for r in rows])
    tables["tab:repr"] = float_table("tab:repr", "Constructive representability. All timing columns are in milliseconds. Order is the zero-based internal coefficient permutation. Preprocessing is reported from the DP runs; combination and total times are measured for each solver.", body)
    rows = read_rows(data, "benchmark_generic_baseline.tsv")
    body = tabular("rlrrrrr", ["$D$", r"$\alpha$", r"$|\prod_i V_i|$", "Pre ms", "DP total", "MITM total", "Product total"],
                   [[r["D"], math(r["alpha"])] + [r[k] for k in ("cartesian_product_size", "preprocessing_ms", "dp_total_ms", "mitm_total_ms", "generic_total_ms")] for r in rows])
    tables["tab:generic"] = float_table("tab:generic", "Internal Cartesian-product baseline on the same inputs as Table~\\ref{tab:repr}. Full routine times include preprocessing and are in milliseconds. This is not a comparison with a computer algebra system.", body)
    rows = read_rows(data, "benchmark_optimisation.tsv")
    body = tabular("rllll", ["$D$", r"$\alpha$", "Internal order", "Original DP states", "Optimised DP states"],
                   [[r["D"], math(r["alpha"]), math(r["internal_order"]), math(r["original_state_counts"]), math(r["optimised_state_counts"])] for r in rows])
    body += "\n" + r"\par\medskip" + "\n"
    body += tabular("rlrrrr", ["$D$", r"$\alpha$", "Uncached pre", "Cached pre", "Original total", "Optimised total"],
                    [[r["D"], math(r["alpha"])] + [r[k] for k in ("uncached_preprocessing_ms", "cached_preprocessing_ms", "original_total_ms", "optimised_total_ms")] for r in rows])
    tables["tab:opt"] = float_table("tab:opt", "Coefficient ordering and caching on inputs from Table~\\ref{tab:repr}. Timings are in milliseconds; ordering minimises the prefix-product upper bound, not necessarily every actual state count.", body)
    rows = read_rows(data, "benchmark_bounded.tsv")
    body = tabular("rrrll", ["$D$", "$B$", "Represented / omitted", "DP states", "Nonzero value counts"],
                   [[r["D"], r["trace_bound"], r["representables"]+" / "+r["truants"], math(r["batched_state_counts"]), math(r["value_counts"])] for r in rows])
    body += "\n" + r"\par\medskip" + "\n"
    body += tabular("rrrrrr", ["$D$", "$B$", "Pre ms", "Combination", "Batched total", "Naive total"],
                    [[r["D"], r["trace_bound"]] + [r[k] for k in ("batched_preprocessing_ms", "batched_combination_ms", "batched_total_ms", "naive_total_ms")] for r in rows])
    tables["tab:bounded"] = float_table("tab:bounded", "Batched versus per-target bounded search. The coefficient lists for $D=5,10,21$ are respectively $[(1,0),(1,0),(1,0)]$, $[(1,0),(4,1)]$ and $[(2,1),(1,0),(1,0)]$. All times are in milliseconds. Phase medians and full-call medians are measured separately.", body)
    rows = read_rows(data, "arithmetic_examples.tsv")
    # Wide truant lists are placed on a separate row, not squeezed into tiny type.
    parts=[]
    for r in rows:
        parts.append(r"$D="+r["D"]+r",\ B="+r["trace_bound"]+r"$, coefficients "+math(r["coeffs"])+r".\par"+"\n"+r"Omitted targets: "+math(r["truants"])+r".\par\smallskip")
    tables["tab:arith"] = float_table("tab:arith", "Exact bounded truant lists. An empty list is a finite verification, not by itself a universality theorem.", "\n".join(parts))
    return tables


def generate_sos(data: Path) -> dict[str, str]:
    """Generate the sum-of-squares article tables from recorded computations.

    Returns
    -------
    dict[str, str]
        Table fragments indexed by stable labels.
    """
    tables={}
    rows=read_rows(data,"sos_exact_length_baseline.tsv")
    body=tabular("rlrrrrr", ["$D$", r"$\alpha$", "Length", "$|S|$", "Pair sums", "Specialised ms", "Box ms"],
        [[r["D"],math(r["alpha"]),math(r["length"]),r["distinct_squares"],r["pair_sums"],f'{float(r["specialised_ms"]):.3f}',f'{float(r["independent_box_ms"]):.3f}'] for r in rows])
    tables["tab:sos-baseline"]=float_table("tab:sos-baseline","Complete exact-length decisions compared with the separate coefficient-box validator. The comparison includes lengths one through five and a nonrepresentable target. Both methods are timed end to end; no decomposition timing is claimed.",body)
    rows=read_rows(data,"sos_balancing_ablation.tsv")
    body=tabular("rrrrrrrr", ["$k$",r"$\Tr(\alpha_k)$",r"$V_{\rm raw}^{\rm tr}$","Raw rows","$|B|$","$|S|$",r"$V_{\rm bal}^{\rm tr}$","Balanced rows"],
        [[r[k] for k in ("k","raw_trace","raw_trace_v_bound","raw_rows","raw_box","raw_squares","balanced_trace_v_bound","balanced_rows")] for r in rows])
    tables["tab:ablation"]=float_table("tab:ablation","Exact structural balancing ablation on the Pell orbit of $18+2\\sqrt{10}$. Cardinalities remain invariant while the unbalanced row-scan overhead grows. The table contains no timing estimates.",body)
    rows=read_rows(data,"sos_cross_field.tsv")
    body=tabular("rrrrrrrr", ["$D$",r"$\#1$",r"$\#2$",r"$\#3$",r"$\#4$",r"$\#5$",r"$\#\infty$",r"$\tau_{\max}$"],
        [[r[k] for k in ("D","len1","len2","len3","len4","len5","infty","tau_max")] for r in rows])
    tables["tab:crossfield"]=float_table("tab:crossfield","Exact-length distributions for nonzero totally positive elements of trace at most $80$. The last column is the first trace attaining the known Pythagoras number.",body)
    rows=read_rows(data,"sos_validation_summary.tsv")
    body=tabular("rrrr",["Fields","Trace bound","Compared elements","Mismatches"],[[r[k] for k in ("fields","trace_bound","elements","mismatches")] for r in rows])
    tables["tab:validation"]=float_table("tab:validation","Compact bounded validation subset. The larger complete software-validation sweep is reported separately.",body)
    return tables


def main() -> None:
    """Publish measured data and generate the article's table fragments."""
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir",type=Path,default=ROOT/"Src/results")
    args=parser.parse_args()
    data=args.input_dir.resolve()
    destination=ROOT/"Src/data"
    destination.mkdir(parents=True,exist_ok=True)
    for source in data.iterdir():
        if source.is_file() and source.suffix in {".json",".tsv",".txt"}:
            shutil.copy2(source,destination/source.name)
    (ROOT/"paper/figures").mkdir(parents=True,exist_ok=True)
    for source in (data/"figures").glob("*"):
        if source.suffix in {".pdf",".png"}:
            shutil.copy2(source,ROOT/"paper/figures"/source.name)
    diagonal=(ROOT/"Src/src/quadratic_diagonal").exists()
    tables=generate_diagonal(data) if diagonal else generate_sos(data)
    folder=ROOT/"paper/tables";folder.mkdir(exist_ok=True)
    for label,text in tables.items():
        (folder/(label.split(":")[-1]+".tex")).write_text(text,encoding="utf-8")
    print(f"Generated {len(tables)} article tables from {data}")


if __name__ == "__main__":
    main()
