
"""
Owner: Member 4.
Builds graphs and summary tables from results/*.csv.

Generated graphs:
1. Exhaustive Search comparison.
2. Dynamic Programming comparison.
3. Exhaustive Search vs Dynamic Programming.
4. Greedy execution time comparison.
5. Greedy solution quality comparison.

TIMEOUT, MEMOUT and TODO results are never treated as execution times.
"""

import csv
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "report" / "figures"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)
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


# --------------------------------------------------
# 3. Read CSV files
# --------------------------------------------------

def load_results():
    """Load experimental results from all CSV files."""

    rows = []

    csv_files = sorted(RESULTS_DIR.glob("*.csv"))

    for file in csv_files:

        # Do not read our generated summary as raw results.
        if file.name == "summary.csv":
            continue

        print(f"Reading {file.name}...")

        with file.open(
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as f:

            reader = csv.DictReader(f)

            required_columns = {
                "algorithm",
                "n",
                "value",
                "time_ms",
                "status",
                "valid",
            }

            if not required_columns.issubset(
                set(reader.fieldnames or [])
            ):
                print(f"Skipping invalid CSV: {file.name}")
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

                except (ValueError, AttributeError, TypeError):
                    print(f"Skipping malformed row in {file.name}")
                    continue

                rows.append(row)

    print(f"Total rows loaded: {len(rows)}")

    return rows


# --------------------------------------------------
# 4. Calculate averages
# --------------------------------------------------

def aggregate_results(rows):
    """Calculate average time and solution value."""

    groups = defaultdict(list)

    for row in rows:

        key = (
            row["algorithm"],
            row["n"]
        )

        groups[key].append(row)

    summary = {}

    for key, items in groups.items():

        successful = [
            row for row in items
            if row["status"] == "OK"
        ]

        # Only successful, positive times are used.
        # Positive values are required for logarithmic plots.
        times = [
            row["time_ms"]
            for row in successful
            if row["time_ms"] is not None
            and row["time_ms"] > 0
        ]

        # Only valid solutions are used for quality comparison.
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
    """Save aggregated data into results/summary.csv."""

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
# 6. General execution-time graph
# --------------------------------------------------

def plot_time(summary, algorithms, title, filename):
    """Plot average execution time against number of items."""

    plt.figure(figsize=(9, 6))

    plotted = False

    for algorithm in algorithms:

        points = []

        for (name, n), data in summary.items():

            if name != algorithm:
                continue

            time = data["mean_time"]

            if time is not None and time > 0:
                points.append((n, time))

        points.sort()

        if points:

            x_values = [point[0] for point in points]
            y_values = [point[1] for point in points]

            plt.plot(
                x_values,
                y_values,
                marker="o",
                label=algorithm
            )

            plotted = True

    if not plotted:

        plt.close()
        print(f"No timing data available for {filename}")
        return

    plt.xlabel("Number of items (n)")
    plt.ylabel("Average execution time (ms)")

    plt.title(title)

    plt.yscale("log")

    plt.grid(
        True,
        which="both",
        linestyle="--",
        alpha=0.4
    )

    plt.legend()
    plt.tight_layout()

    output = FIGURES_DIR / filename

    plt.savefig(output, format="pdf")
    plt.close()

    print(f"Graph saved: {output}")


# --------------------------------------------------
# 7. Exhaustive Search vs Dynamic Programming
# --------------------------------------------------

def plot_exhaustive_vs_dp(summary):
    """
    Compare successful execution times of exhaustive
    search and dynamic programming.

    Each algorithm is plotted only for sizes where
    it has successful experimental results.
    """

    algorithms = EXHAUSTIVE + DYNAMIC_PROGRAMMING

    plt.figure(figsize=(9, 6))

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

            x_values = [point[0] for point in points]
            y_values = [point[1] for point in points]

            plt.plot(
                x_values,
                y_values,
                marker="o",
                label=algorithm
            )

            plotted = True

    if not plotted:

        plt.close()
        print("No data for Exhaustive vs DP comparison.")
        return

    plt.xlabel("Number of items (n)")
    plt.ylabel("Average execution time (ms)")

    plt.title("Exhaustive Search vs Dynamic Programming")

    plt.yscale("log")

    plt.grid(
        True,
        which="both",
        linestyle="--",
        alpha=0.4
    )

    plt.legend()
    plt.tight_layout()

    output = FIGURES_DIR / "exhaustive_vs_dp.pdf"

    plt.savefig(output, format="pdf")
    plt.close()

    print(f"Graph saved: {output}")


# --------------------------------------------------
# 8. Greedy solution quality
# --------------------------------------------------

def plot_greedy_quality(summary):
    """Compare average valid solution values of greedy algorithms."""

    plt.figure(figsize=(9, 6))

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

            x_values = [point[0] for point in points]
            y_values = [point[1] for point in points]

            plt.plot(
                x_values,
                y_values,
                marker="o",
                label=algorithm
            )

            plotted = True

    if not plotted:

        plt.close()
        print("No valid greedy solution values available.")
        return

    plt.xlabel("Number of items (n)")
    plt.ylabel("Average solution value")

    plt.title("Greedy Strategies - Solution Quality")

    plt.grid(
        True,
        linestyle="--",
        alpha=0.4
    )

    plt.legend()
    plt.tight_layout()

    output = FIGURES_DIR / "greedy_quality.pdf"

    plt.savefig(output, format="pdf")
    plt.close()

    print(f"Graph saved: {output}")


# --------------------------------------------------
# 9. Main program
# --------------------------------------------------

def main():

    print("\n===== KNAPSACK RESULTS VISUALIZATION =====\n")

    rows = load_results()

    if not rows:

        print("No experimental CSV data found.")
        print("Run the benchmark runner first.")

        return

    summary = aggregate_results(rows)

    save_summary(summary)

    # Graph 1: Exhaustive Search
    plot_time(
        summary,
        EXHAUSTIVE,
        "Exhaustive Search Algorithms",
        "exhaustive_comparison.pdf"
    )

    # Graph 2: Dynamic Programming
    plot_time(
        summary,
        DYNAMIC_PROGRAMMING,
        "Dynamic Programming Algorithms",
        "dp_comparison.pdf"
    )

    # Graph 3: Exhaustive Search vs DP
    plot_exhaustive_vs_dp(summary)

    # Graph 4: Greedy execution time
    plot_time(
        summary,
        GREEDY,
        "Greedy Strategies - Execution Time",
        "greedy_time.pdf"
    )

    # Graph 5: Greedy solution quality
    plot_greedy_quality(summary)

    print("\n===== VISUALIZATION COMPLETED =====\n")


if __name__ == "__main__":
    main()
