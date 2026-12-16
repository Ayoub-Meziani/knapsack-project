
"""
Owner: Member 4.
Builds the four required graph groups from results/*.csv.

Generated PDF files:
1. Exhaustive Search comparison.
2. Dynamic Programming comparison.
3. Exhaustive Search vs Dynamic Programming.
4. Greedy comparison (two pages: time and solution quality).

TIMEOUT, MEMOUT and TODO are never plotted as execution times.
"""

import csv
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "report" / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Algorithm groups
# --------------------------------------------------

EXHAUSTIVE = [
    "dfs_recursive",
    "dfs_iterative",
    "bfs",
]

DYNAMIC_PROGRAMMING = [
    "dp_topdown",
    "dp_bottomup",
]

GREEDY = [
    "greedy_value",
    "greedy_weight",
    "greedy_ratio",
]

EXPECTED_FILES = [
    "final_exhaustive.csv",
    "final_dp.csv",
    "final_greedy.csv",
]


# --------------------------------------------------
# 3. Read CSV files
# --------------------------------------------------

def load_results():
    """Load the three final experimental CSV files."""

    rows = []

    for filename in EXPECTED_FILES:

        file = RESULTS_DIR / filename

        if not file.exists():
            print(f"WARNING: Missing file: {filename}")
            continue

        print(f"Reading {filename}...")

        with file.open(
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as f:

            reader = csv.DictReader(f)

            required = {
                "algorithm",
                "n",
                "value",
                "time_ms",
                "status",
                "valid",
            }

            if not required.issubset(
                set(reader.fieldnames or [])
            ):
                print(f"ERROR: Invalid CSV columns in {filename}")
                continue

            for row in reader:

                try:
                    row["n"] = int(row["n"])

                    row["time_ms"] = (
                        float(row["time_ms"])
                        if row["time_ms"].strip()
                        else None
                    )

                    row["value"] = (
                        float(row["value"])
                        if row["value"].strip()
                        else None
                    )

                    row["status"] = row["status"].strip().upper()
                    row["valid"] = row["valid"].strip().lower()
                    row["algorithm"] = row["algorithm"].strip()

                except (ValueError, AttributeError, TypeError):
                    print(f"Skipping malformed row in {filename}")
                    continue

                rows.append(row)

    print(f"Total rows loaded: {len(rows)}")

    return rows


# --------------------------------------------------
# 4. Calculate averages
# --------------------------------------------------

def aggregate_results(rows):
    """Calculate average time and solution value per algorithm and size."""

    groups = defaultdict(list)

    for row in rows:
        key = (row["algorithm"], row["n"])
        groups[key].append(row)

    summary = {}

    for key, items in groups.items():

        successful = [
            row for row in items
            if row["status"] == "OK"
        ]

        # Only successful, positive execution times.
        times = [
            row["time_ms"]
            for row in successful
            if row["time_ms"] is not None
            and row["time_ms"] > 0
        ]

        # Only valid successful solutions.
        values = [
            row["value"]
            for row in successful
            if row["value"] is not None
            and row["valid"] == "yes"
        ]

        summary[key] = {

            "mean_time": (
                sum(times) / len(times)
                if times else None
            ),

            "mean_value": (
                sum(values) / len(values)
                if values else None
            ),

            "ok": len(successful),

            "timeout": sum(
                row["status"] == "TIMEOUT"
                for row in items
            ),

            "memout": sum(
                row["status"] == "MEMOUT"
                for row in items
            ),

            "todo": sum(
                row["status"] == "TODO"
                for row in items
            ),

            "invalid": sum(
                row["status"] == "OK"
                and row["valid"] != "yes"
                for row in items
            ),

            "total": len(items),
        }

    return summary


# --------------------------------------------------
# 5. Export summary table
# --------------------------------------------------

def save_summary(summary):
    """Save aggregated results in results/summary.csv."""

    output = RESULTS_DIR / "summary.csv"

    with output.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "algorithm",
            "n",
            "mean_time_ms",
            "mean_value",
            "ok",
            "timeout",
            "memout",
            "todo",
            "invalid",
            "total",
        ])

        for (algorithm, n), data in sorted(summary.items()):

            writer.writerow([
                algorithm,
                n,
                data["mean_time"],
                data["mean_value"],
                data["ok"],
                data["timeout"],
                data["memout"],
                data["todo"],
                data["invalid"],
                data["total"],
            ])

    print(f"Summary saved: {output}")


# --------------------------------------------------
# 6. General execution-time plotting function
# --------------------------------------------------

def plot_time(ax, summary, algorithms, title):
    """Draw average execution time against number of items."""

    plotted = False

    for algorithm in algorithms:

        points = [
            (n, data["mean_time"])
            for (name, n), data in summary.items()
            if name == algorithm
            and data["mean_time"] is not None
            and data["mean_time"] > 0
        ]

        points.sort()

        if points:

            x_values = [p[0] for p in points]
            y_values = [p[1] for p in points]

            ax.plot(
                x_values,
                y_values,
                marker="o",
                label=algorithm
            )

            plotted = True

    ax.set_xlabel("Number of items (n)")
    ax.set_ylabel("Average execution time (ms)")
    ax.set_title(title)

    ax.set_yscale("log")

    ax.grid(
        True,
        which="both",
        linestyle="--",
        alpha=0.4
    )

    if plotted:
        ax.legend()

    return plotted


def save_time_graph(summary, algorithms, title, filename):
    """Create and save one execution-time PDF graph."""

    fig, ax = plt.subplots(figsize=(9, 6))

    plotted = plot_time(
        ax,
        summary,
        algorithms,
        title
    )

    if not plotted:
        plt.close(fig)
        print(f"No data available for {filename}")
        return

    fig.tight_layout()

    output = FIGURES_DIR / filename

    fig.savefig(output, format="pdf")
    plt.close(fig)

    print(f"Created: {output.name}")


# --------------------------------------------------
# 7. Exhaustive Search vs Dynamic Programming
# --------------------------------------------------

def plot_exhaustive_vs_dp(summary):
    """
    Compare all five 0/1 algorithms using only sizes
    where every algorithm has successful timing data.
    """

    algorithms = EXHAUSTIVE + DYNAMIC_PROGRAMMING

    successful_sizes = []

    for algorithm in algorithms:

        sizes = {
            n
            for (name, n), data in summary.items()
            if name == algorithm
            and data["mean_time"] is not None
            and data["mean_time"] > 0
        }

        successful_sizes.append(sizes)

    if not successful_sizes:
        print("No successful sizes for Exhaustive vs DP.")
        return

    common_sizes = sorted(
        set.intersection(*successful_sizes)
    )

    if not common_sizes:
        print("No common successful sizes for Exhaustive vs DP.")
        return

    fig, ax = plt.subplots(figsize=(9, 6))

    for algorithm in algorithms:

        points = [
            (n, summary[(algorithm, n)]["mean_time"])
            for n in common_sizes
        ]

        points.sort()

        x_values = [p[0] for p in points]
        y_values = [p[1] for p in points]

        ax.plot(
            x_values,
            y_values,
            marker="o",
            label=algorithm
        )

    ax.set_xlabel("Number of items (n)")
    ax.set_ylabel("Average execution time (ms)")

    ax.set_title(
        "Exhaustive Search vs Dynamic Programming\n"
        "Common Successful Sizes"
    )

    ax.set_yscale("log")

    ax.grid(
        True,
        which="both",
        linestyle="--",
        alpha=0.4
    )

    ax.legend()
    fig.tight_layout()

    output = FIGURES_DIR / "3_exhaustive_vs_dp.pdf"

    fig.savefig(output, format="pdf")
    plt.close(fig)

    print(f"Created: {output.name}")
    print(f"Common successful sizes: {common_sizes}")


# --------------------------------------------------
# 8. Greedy comparison: two pages in one PDF
# --------------------------------------------------

def plot_greedy_quality(ax, summary):
    """Draw average valid solution values for greedy algorithms."""

    plotted = False

    for algorithm in GREEDY:

        points = [
            (n, data["mean_value"])
            for (name, n), data in summary.items()
            if name == algorithm
            and data["mean_value"] is not None
        ]

        points.sort()

        if points:

            x_values = [p[0] for p in points]
            y_values = [p[1] for p in points]

            ax.plot(
                x_values,
                y_values,
                marker="o",
                label=algorithm
            )

            plotted = True

    ax.set_xlabel("Number of items (n)")
    ax.set_ylabel("Average solution value")

    ax.set_title("Greedy Strategies - Solution Quality")

    ax.grid(
        True,
        linestyle="--",
        alpha=0.4
    )

    if plotted:
        ax.legend()

    return plotted


def save_greedy_graphs(summary):
    """
    Save Greedy execution time and solution quality
    as two pages inside one PDF file.
    """

    output = FIGURES_DIR / "4_greedy_comparison.pdf"

    with PdfPages(output) as pdf:

        # Page 1: Execution time
        fig, ax = plt.subplots(figsize=(9, 6))

        plot_time(
            ax,
            summary,
            GREEDY,
            "Greedy Strategies - Execution Time"
        )

        fig.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

        # Page 2: Solution quality
        fig, ax = plt.subplots(figsize=(9, 6))

        plot_greedy_quality(ax, summary)

        fig.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

    print(f"Created: {output.name} (2 pages)")


# --------------------------------------------------
# 9. Main program
# --------------------------------------------------

def main():

    print("\n===== KNAPSACK GRAPH GENERATION =====\n")

    rows = load_results()

    if not rows:
        print("No experimental CSV data found.")
        print("Check the files inside results/.")
        return

    summary = aggregate_results(rows)

    save_summary(summary)

    # Graph group 1: Exhaustive Search
    save_time_graph(
        summary,
        EXHAUSTIVE,
        "Exhaustive Search Algorithms",
        "1_exhaustive_comparison.pdf"
    )

    # Graph group 2: Dynamic Programming
    save_time_graph(
        summary,
        DYNAMIC_PROGRAMMING,
        "Dynamic Programming Algorithms",
        "2_dp_comparison.pdf"
    )

    # Graph group 3: Exhaustive Search vs DP
    plot_exhaustive_vs_dp(summary)

    # Graph group 4: Greedy (two pages, one PDF)
    save_greedy_graphs(summary)

    print("\n===== GRAPH GENERATION COMPLETED =====\n")


if __name__ == "__main__":
    main()
