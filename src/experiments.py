"""Run with python -m src.experiments. All scenario parameters are illustrative."""

import csv
from pathlib import Path

from .models import adoption_rate, peak_adopters, peak_rate, peak_time, time_to_fraction

N, A0 = 100_000, 100
# Illustrative (external, social) rates per month.
SCENARIOS = {
    "baseline": (0.01, 0.09),
    "increased_external": (0.02, 0.09),
    "increased_social": (0.01, 0.18),
    "external_only": (0.01, 0),
    "social_only": (0, 0.09),
}


def main():
    path = Path(__file__).resolve().parents[1] / "outputs/theoretical_results.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["scenario", "p", "q", "initial_rate", "peak_time",
                         "peak_adopters", "peak_rate", "time_50_percent", "time_90_percent"])
        for name, (p, q) in SCENARIOS.items():
            args = N, A0, p, q
            values = [
                adoption_rate(A0, N, p, q),
                peak_time(*args),
                peak_adopters(*args),
                peak_rate(*args),
                *time_to_fraction([0.5, 0.9], *args),
            ]
            writer.writerow([name, p, q, *(f"{value:.6f}" for value in values)])


if __name__ == "__main__":
    main()
