
"""Owner: Member 4.
Builds graphs and summary tables from results/*.csv.
"""

import csv
import math
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "report" / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)

ALGORITHMS = {
    "exhaustive": [
        "dfs_recursive",
        "dfs_iterative",
        "bfs",
    ],
    "dp": [
        "dp_topdown",
        "dp_bottomup",
    ],
    "greedy": [
        "greedy_value",
        "greedy_weight",
        "greedy_ratio",
    ],
}

ALL_ALGORITHMS = (
    ALGORITHMS["exhaustive"]
    + ALGORITHMS["dp"]
    + ALGORITHMS["greedy"]
)


def load_results():
    """Read all CSV files from results/."""
    rows = []

    files = sorted(RESULTS_DIR.glob("*.csv"))

    if not files:
        print("No CSV files found in results/")
        return rows

    for file in files:
        print(f"Reading: {file.name}")

        with file.open("r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)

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
                    continue

                rows.append(row)

    print(f"Loaded {len(rows)} rows.")
    return rows


def aggregate(rows):
    """Calculate average time and value for each algorithm and size."""
    groups = defaultdict(list)

    for row in rows:
        groups[(row["algorithm"], row["n"])].append(row)

    summary = {}

    for key, items in groups.items():
        successful = [
            r for r in items
            if r["status"] == "OK"
        ]

        timed = [
            r["time_ms"] for r in successful
            if r["time_ms"] is not None and r["time_ms"] > 0
        ]

        valid_values = [
            r["value"] for r in successful
            if r["value"] is not None and r["valid"] == "yes"
        ]

        summary[key] = {
            "mean_time": sum(timed) / len(timed) if timed else None,
            "mean_value": (
                sum(valid_values) / len(valid_values)
                if valid_values else None
            ),
            "ok": len(successful),
            "timeout": sum(r["status"] == "TIMEOUT" for r in items),
            "memout": sum(r["status"] == "MEMOUT" for r in items),
            "invalid": sum(
                r["status"] == "OK" and r["valid"] != "yes"
                for r in items
            ),
            "total": len(items),
        }

    return summary


def save_summary(summary):
    """Save aggregated results as a CSV table."""
    output = RESULTS_DIR / "summary.csv"

    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "algorithm",
            "n",
            "mean_time_ms",
            "mean_value",
            "ok",
            "timeout",
            "memout",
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
                data["invalid"],
                data["total"],
            ])

    print(f"Summary saved: {output}")


def plot_time(summary, algorithms, title, filename):
    """Plot average execution time against n."""
    plt.figure(figsize=(9, 6))
    plotted = False

    for algorithm in algorithms:
        points = [
            (n, data["mean_time"])
            for (name, n), data in summary.items()
            if name == algorithm and data["mean_time"] is not None
        ]

        points.sort()

        if points:
            x, y = zip(*points)
            plt.plot(x, y, marker="o", label=algorithm)
            plotted = True

    if not plotted:
        plt.close()
        print(f"No timing data for {filename}")
        return

    plt.xlabel("Number of items (n)")
    plt.ylabel("Average execution time (ms)")
    plt.title(title)
    plt.yscale("log")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / filename)
    plt.close()

    print(f"Created: {filename}")


def plot_exhaustive_vs_dp(summary):
    """Compare exhaustive search and DP on common successful sizes."""
    algorithms = ALGORITHMS["exhaustive"] + ALGORITHMS["dp"]

    available_sizes = []

    for algorithm in algorithms:
        sizes = {
            n for (name, n), data in summary.items()
            if name == algorithm and data["mean_time"] is not None
        }
        available_sizes.append(sizes)

    if not available_sizes:
        return

    common_sizes = set.intersection(*available_sizes)

    if not common_sizes:
        print("No common successful sizes for exhaustive vs DP.")
        return

    plt.figure(figsize=(9, 6))

    for algorithm in algorithms:
        points = [
            (n, summary[(algorithm, n)]["mean_time"])
            for n in common_sizes
        ]
        points.sort()

        x, y = zip(*points)
        plt.plot(x, y, marker="o", label=algorithm)

    plt.xlabel("Number of items (n)")
    plt.ylabel("Average execution time (ms)")
    plt.title("Exhaustive Search vs Dynamic Programming")
    plt.yscale("log")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()

    filename = "exhaustive_vs_dp.pdf"
    plt.savefig(FIGURES_DIR / filename)
    plt.close()

    print(f"Created: {filename}")


def plot_greedy_quality(summary):
    """Compare average solution values of greedy strategies."""
    plt.figure(figsize=(9, 6))
    plotted = False

    for algorithm in ALGORITHMS["greedy"]:
        points = [
            (n, data["mean_value"])
            for (name, n), data in summary.items()
            if name == algorithm and data["mean_value"] is not None
        ]

        points.sort()

        if points:
            x, y = zip(*points)
            plt.plot(x, y, marker="o", label=algorithm)
            plotted = True

    if not plotted:
        plt.close()
        print("No valid greedy solution values available.")
        return

    plt.xlabel("Number of items (n)")
    plt.ylabel("Average solution value")
    plt.title("Greedy Strategies - Solution Quality")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()

    filename = "greedy_quality.pdf"
    plt.savefig(FIGURES_DIR / filename)
    plt.close()

    print(f"Created: {filename}")


def main():
    rows = load_results()

    if not rows:
        print("Nothing to plot yet.")
        return

    summary = aggregate(rows)

    save_summary(summary)

    plot_time(
        summary,
        ALGORITHMS["exhaustive"],
        "Exhaustive Search Algorithms",
        "exhaustive_comparison.pdf",
    )

    plot_time(
        summary,
        ALGORITHMS["dp"],
        "Dynamic Programming Algorithms",
        "dp_comparison.pdf",
    )

    plot_exhaustive_vs_dp(summary)

    plot_time(
        summary,
        ALGORITHMS["greedy"],
        "Greedy Strategies - Execution Time",
        "greedy_time.pdf",
    )

    plot_greedy_quality(summary)

    print("\nAll available graphs have been generated.")


if __name__ == "__main__":
    main()
