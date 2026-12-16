"""
Owner: Member 4 (Foxxx). Graph fixes for the final report: Ayoub (lead).

Builds the four required graph groups from the final campaign CSVs
(results/final_exhaustive.csv, results/final_dp.csv, results/final_greedy.csv):

1. 1_exhaustive_comparison.pdf  Exhaustive search: mean time against n. A point where not
                                every instance is OK shows its OK count; sizes where an
                                algorithm solved nothing are marked above the time limit.
2. 2_dp_comparison.pdf          Top-Down vs Bottom-Up DP, log-log, on the instances solved
                                by BOTH; the runs that failed are listed per n.
3. 3_exhaustive_vs_dp.pdf       The five 0/1 algorithms at n = 10, 20, 30 on the same
                                instances; an algorithm is drawn at a size only if it is OK
                                on all of them.
4. 4_greedy_comparison.pdf      Page 1: mean time against n.
                                Page 2: mean quality gap (ratio - rule) / ratio in % per n,
                                and per family at n = 1000.

TIMEOUT and MEMOUT runs are never plotted as execution times.

Usage: python scripts/plots.py [--png DIR]     (--png also writes PNG previews into DIR)
"""

import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "report" / "figures"

EXHAUSTIVE = ["dfs_recursive", "dfs_iterative", "bfs"]
DYNAMIC_PROGRAMMING = ["dp_topdown", "dp_bottomup"]
GREEDY = ["greedy_value", "greedy_weight", "greedy_ratio"]

LABEL = {
    "dfs_recursive": "Recursive DFS",
    "dfs_iterative": "Iterative DFS",
    "bfs": "BFS",
    "dp_topdown": "Top-Down DP",
    "dp_bottomup": "Bottom-Up DP",
    "greedy_value": "Highest value first",
    "greedy_weight": "Lowest weight first",
    "greedy_ratio": "Highest ratio first",
}

# Colour-blind-safe colours (Okabe-Ito) and one marker per algorithm, same in every graph.
STYLE = {
    "dfs_recursive": ("#0072B2", "o"),
    "dfs_iterative": ("#56B4E9", "s"),
    "bfs": ("#009E73", "^"),
    "dp_topdown": ("#D55E00", "D"),
    "dp_bottomup": ("#E69F00", "v"),
    "greedy_value": ("#CC79A7", "o"),
    "greedy_weight": ("#009E73", "s"),
    "greedy_ratio": ("#0072B2", "^"),
}

TIME_LIMIT_MS = 10_000  # --timeout 10 in bench/run_campaign.sh
PDF_META = {"CreationDate": None}  # no timestamp: regenerating gives the same file
PNG_DIR = None

plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 10,
    "legend.fontsize": 8,
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.35,
})


# --------------------------------------------------
# Reading the campaign CSVs
# --------------------------------------------------

def load(name):
    """Rows of one campaign CSV, numeric columns converted."""
    rows = []
    with (RESULTS_DIR / name).open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            r["n"] = int(r["n"])
            r["W"] = int(r["W"])
            r["time_ms"] = float(r["time_ms"]) if r["time_ms"] else None
            r["value"] = float(r["value"]) if r["value"] else None
            rows.append(r)
    print(f"Read {len(rows)} rows from {name}")
    return rows


def index(rows):
    """{(algorithm, n): [rows]} and {(algorithm, instance_id): row}."""
    by_size, by_inst = defaultdict(list), {}
    for r in rows:
        by_size[r["algorithm"], r["n"]].append(r)
        by_inst[r["algorithm"], r["instance_id"]] = r
    return by_size, by_inst


def failures(rs):
    """'9 TIMEOUT, 1 MEMOUT' for the runs that are not OK ('' if all OK)."""
    c = Counter(r["status"] for r in rs)
    return ", ".join(f"{c[s]} {s}" for s in ("TIMEOUT", "MEMOUT") if c[s])


def save(fig, name):
    fig.savefig(FIGURES_DIR / name, format="pdf", metadata=PDF_META)
    if PNG_DIR:
        fig.savefig(PNG_DIR / name.replace(".pdf", ".png"), dpi=150)
    plt.close(fig)
    print(f"Created {name}")


def note(ax, text, x=0.02, y=0.98, va="top", ha="left"):
    ax.text(x, y, text, transform=ax.transAxes, va=va, ha=ha, fontsize=7,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="0.7", alpha=0.95))


# --------------------------------------------------
# 1. Exhaustive search
# --------------------------------------------------

def figure_exhaustive(rows):
    by_size, _ = index(rows)
    sizes = sorted({r["n"] for r in rows})
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    fail_y = TIME_LIMIT_MS * 3
    failed = defaultdict(list)  # n -> [(algorithm, status, count, total)]

    for k, a in enumerate(EXHAUSTIVE):
        color, marker = STYLE[a]
        xs, ys = [], []
        for n in sizes:
            rs = by_size[a, n]
            ok = [r for r in rs if r["status"] == "OK"]
            if ok:
                m = mean(r["time_ms"] for r in ok)
                xs.append(n)
                ys.append(m)
                if len(ok) < len(rs):
                    ax.annotate(f"{len(ok)}/{len(rs)} OK\n({failures(rs)};\nmean of OK runs)",
                                xy=(n, m), xytext=(10, -30), textcoords="offset points",
                                fontsize=7, color=color,
                                arrowprops=dict(arrowstyle="-", color=color, lw=0.6))
            else:
                status, count = Counter(r["status"] for r in rs).most_common(1)[0]
                failed[n].append((a, status, count, len(rs)))
                ax.plot([n + (k - 1) * 0.8], [fail_y], marker="x", ms=8, mew=2,
                        color=color, linestyle="none")
        ax.plot(xs, ys, color=color, marker=marker, label=LABEL[a])

    # Growth guide: 2^n through the recursive DFS mean at n = 20.
    ref = mean(r["time_ms"] for r in by_size["dfs_recursive", 20] if r["status"] == "OK")
    gx = [10, 30]
    ax.plot(gx, [ref * 2 ** (x - 20) for x in gx], color="0.45", lw=0.9, ls=":",
            label=r"$\propto 2^n$ (through recursive DFS at $n=20$)")

    ax.axhline(TIME_LIMIT_MS, color="0.4", lw=0.8, ls="--")
    ax.text(40, TIME_LIMIT_MS * 1.25, "time limit 10 s", fontsize=7, color="0.3", ha="center")

    # Sizes where some algorithms solved nothing: label next to their crosses.
    # Sizes where all of them failed: one box with an arrow, below the crosses.
    for n, lst in sorted(failed.items()):
        if len(lst) < len(EXHAUSTIVE):
            for a, s, c, t in lst:
                ax.text(n + 1.6, fail_y, f"{LABEL[a]}: {s} {c}/{t}", fontsize=7,
                        color=STYLE[a][0], va="center")
            continue
        lines = [f"n = {n}: all fail"] + [f"{LABEL[a]}: {s} {c}/{t}" for a, s, c, t in lst]
        ax.annotate("\n".join(lines), xy=(n, fail_y), xytext=(n - 3, 0.1), textcoords="data",
                    fontsize=7, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="0.7"),
                    arrowprops=dict(arrowstyle="->", color="0.4", lw=0.7))

    ax.set_yscale("log")
    ax.set_ylim(1e-3, 2e5)
    ax.set_xlim(sizes[0] - 3, sizes[-1] + 5)
    ax.set_xticks(sizes)
    ax.set_xlabel("Number of items $n$")
    ax.set_ylabel("Mean time per instance (ms, log scale)")
    ax.set_title("Exhaustive search: time against $n$ (crosses: no run OK)")
    ax.legend(loc="upper left")
    fig.tight_layout()
    save(fig, "1_exhaustive_comparison.pdf")


# --------------------------------------------------
# 2. Dynamic programming
# --------------------------------------------------

def figure_dp(rows):
    by_size, by_inst = index(rows)
    sizes = sorted({r["n"] for r in rows})
    curves = {a: [] for a in DYNAMIC_PROGRAMMING}  # (n, mean time, share solved by both)
    notes = []

    for n in sizes:
        ids = sorted(r["instance_id"] for r in by_size["dp_topdown", n])
        both = [i for i in ids
                if all(by_inst[a, i]["status"] == "OK" for a in DYNAMIC_PROGRAMMING)]
        for a in DYNAMIC_PROGRAMMING:
            if both:
                curves[a].append((n, mean(by_inst[a, i]["time_ms"] for i in both),
                                  len(both) / len(ids)))
        parts = [f"{short} {failures(by_size[a, n])}"
                 for a, short in (("dp_topdown", "TD"), ("dp_bottomup", "BU"))
                 if failures(by_size[a, n])]
        if parts:
            notes.append(f"n={n:<6} both OK {len(both):>3}/{len(ids):<4} " + ";  ".join(parts))

    fig = plt.figure(figsize=(6.4, 5.0))
    ax = fig.add_axes([0.12, 0.31, 0.85, 0.62])
    # The line joins only the sizes where both DPs solved at least half of the instances;
    # beyond, the means cover a small, easy subset, so the points are left unconnected.
    for a in DYNAMIC_PROGRAMMING:
        color, marker = STYLE[a]
        line = [p for p in curves[a] if p[2] >= 0.5]
        ax.plot([p[0] for p in line], [p[1] for p in line], color=color, lw=1.5,
                label=LABEL[a], marker=marker)
        sub = [p for p in curves[a] if p[2] < 1]
        ax.plot([p[0] for p in sub], [p[1] for p in sub], linestyle="none", marker=marker,
                markerfacecolor="white", markeredgecolor=color, markeredgewidth=1.3)
    ax.plot([], [], linestyle="none", marker="o", markerfacecolor="white", markeredgecolor="0.3",
            label="hollow: mean over the subset solved by both\n(not joined: under 50% solved by both)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Number of items $n$ (log scale)")
    ax.set_ylabel("Mean time per instance (ms, log scale)")
    ax.set_title("Top-Down vs Bottom-Up DP (instances solved by both)")
    ax.legend(loc="lower right")
    fig.text(0.12, 0.015, "Runs not OK (TD = Top-Down, BU = Bottom-Up):\n" + "\n".join(notes),
             fontsize=7, family="monospace", va="bottom", ha="left")
    save(fig, "2_dp_comparison.pdf")


# --------------------------------------------------
# 3. Exhaustive search vs dynamic programming
# --------------------------------------------------

def figure_exhaustive_vs_dp(exh_rows, dp_rows):
    by_size, by_inst = index(exh_rows + dp_rows)
    sizes = [10, 20, 30]
    left_out = []
    fig, ax = plt.subplots(figsize=(6.4, 4.4))

    for a in EXHAUSTIVE + DYNAMIC_PROGRAMMING:
        xs, ys = [], []
        for n in sizes:
            ids = sorted(r["instance_id"] for r in by_size["dfs_recursive", n])
            dp_ids = sorted(r["instance_id"] for r in by_size["dp_bottomup", n])
            if ids != dp_ids:
                sys.exit(f"n={n}: the exhaustive and DP samples differ")
            rs = [by_inst[a, i] for i in ids]
            ok = sum(r["status"] == "OK" for r in rs)
            if ok == len(rs):
                xs.append(n)
                ys.append(mean(r["time_ms"] for r in rs))
            else:
                left_out.append(f"{LABEL[a]}, n={n}: {ok}/{len(rs)} OK ({failures(rs)})")
        color, marker = STYLE[a]
        ax.plot(xs, ys, color=color, marker=marker, label=LABEL[a])

    count = len(by_size["dfs_recursive", sizes[0]])
    note(ax, f"Same {count} instances at each $n$ for every algorithm.\n"
             "Not drawn (not OK on all of them):\n" + "\n".join(left_out),
         x=0.98, y=0.03, va="bottom", ha="right")
    ax.set_yscale("log")
    ax.set_xticks(sizes)
    ax.set_xlim(8, 32)
    ax.set_xlabel("Number of items $n$")
    ax.set_ylabel("Mean time per instance (ms, log scale)")
    ax.set_title("Exhaustive search vs dynamic programming")
    ax.legend(loc="upper left")
    fig.tight_layout()
    save(fig, "3_exhaustive_vs_dp.pdf")


# --------------------------------------------------
# 4. Greedy strategies (two pages in one PDF)
# --------------------------------------------------

def gaps(rows):
    """{rule: {instance_id: (ratio - rule) / ratio * 100}} for the value and weight rules."""
    _, by_inst = index(rows)
    ids = sorted({r["instance_id"] for r in rows})
    out = {a: {} for a in GREEDY[:2]}
    for i in ids:
        best = by_inst["greedy_ratio", i]["value"]
        for a in GREEDY[:2]:
            v = by_inst[a, i]["value"]
            if best and v is not None:
                out[a][i] = (best - v) / best * 100
    return out


def figure_greedy(rows):
    by_size, by_inst = index(rows)
    sizes = sorted({r["n"] for r in rows})
    path = FIGURES_DIR / "4_greedy_comparison.pdf"

    with PdfPages(path, metadata=PDF_META) as pdf:
        # Page 1: execution time.
        fig, ax = plt.subplots(figsize=(6.4, 4.4))
        for a in GREEDY:
            color, marker = STYLE[a]
            ys = [mean(r["time_ms"] for r in by_size[a, n] if r["status"] == "OK") for n in sizes]
            ax.plot(sizes, ys, color=color, marker=marker, label=LABEL[a])
            if a == "greedy_ratio":
                end = ys[-1]
        top = sizes[-1] * math.log2(sizes[-1])
        ax.plot(sizes, [end * n * math.log2(n) / top for n in sizes], color="0.45", lw=0.9,
                ls=":", label=r"$\propto n\log_2 n$ (through ratio rule at largest $n$)")
        count = len(by_size["greedy_ratio", sizes[0]])
        note(ax, f"{count} instances per size, all runs OK", x=0.98, y=0.03, va="bottom", ha="right")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Number of items $n$ (log scale)")
        ax.set_ylabel("Mean time per instance (ms, log scale)")
        ax.set_title("Greedy strategies: execution time")
        ax.legend(loc="upper left")
        fig.tight_layout()
        pdf.savefig(fig)
        if PNG_DIR:
            fig.savefig(PNG_DIR / "4_greedy_comparison_p1.png", dpi=150)
        plt.close(fig)

        # Page 2: solution quality relative to the (optimal) ratio rule.
        g = gaps(rows)
        n_of = {r["instance_id"]: r["n"] for r in rows}
        fam_of = {r["instance_id"]: r["family"] for r in rows}
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.4, 7.6),
                                       gridspec_kw={"height_ratios": [1, 1.25]})
        for a in GREEDY[:2]:
            color, marker = STYLE[a]
            ys = [mean(v for i, v in g[a].items() if n_of[i] == n) for n in sizes]
            ax1.plot(sizes, ys, color=color, marker=marker, label=LABEL[a])
        ax1.axhline(0, color=STYLE["greedy_ratio"][0], lw=1.2, ls="--",
                    label=LABEL["greedy_ratio"] + " (reference, optimal)")
        ax1.set_xscale("log")
        ax1.set_xlabel("Number of items $n$ (log scale)")
        ax1.set_ylabel("Mean gap to ratio rule (%)")
        ax1.set_title("(a) Mean gap (ratio $-$ rule) / ratio, per $n$")
        ax1.legend(loc="best")

        n_fam = 1000
        fams = sorted({fam_of[i] for i in g["greedy_value"] if n_of[i] == n_fam})
        h = 0.38
        for k, a in enumerate(GREEDY[:2]):
            color, _ = STYLE[a]
            vals = [mean(v for i, v in g[a].items() if n_of[i] == n_fam and fam_of[i] == f)
                    for f in fams]
            pos = [j + (k - 0.5) * h for j in range(len(fams))]
            ax2.barh(pos, vals, height=h, color=color, label=LABEL[a])
            for p, v in zip(pos, vals):
                ax2.text(v + 0.4, p, f"{v:.1f}", va="center", fontsize=6.5, color="0.25")
        ax2.set_xlim(0, ax2.get_xlim()[1] * 1.1)  # room for the value labels
        ax2.set_yticks(range(len(fams)))
        ax2.set_yticklabels([f.replace("_", " ") for f in fams])
        ax2.invert_yaxis()
        ax2.set_xlabel("Mean gap to ratio rule (%)")
        ax2.set_title(f"(b) Mean gap per instance family, $n={n_fam}$")
        ax2.legend(loc="lower right")
        ax2.grid(axis="y", visible=False)
        fig.tight_layout()
        pdf.savefig(fig)
        if PNG_DIR:
            fig.savefig(PNG_DIR / "4_greedy_comparison_p2.png", dpi=150)
        plt.close(fig)
    print("Created 4_greedy_comparison.pdf (2 pages)")


# --------------------------------------------------
# Main program
# --------------------------------------------------

def main():
    global PNG_DIR
    if len(sys.argv) == 3 and sys.argv[1] == "--png":
        PNG_DIR = Path(sys.argv[2])
        PNG_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    exhaustive = load("final_exhaustive.csv")
    dp = load("final_dp.csv")
    greedy = load("final_greedy.csv")

    figure_exhaustive(exhaustive)
    figure_dp(dp)
    figure_exhaustive_vs_dp(exhaustive, dp)
    figure_greedy(greedy)


if __name__ == "__main__":
    main()
