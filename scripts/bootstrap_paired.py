"""Gepaarter Bootstrap-Vergleich für zwei Benchmark-Läufe (ohne vs. mit InnerLayer).

Rechnet den mittleren Gewinn (treatment - baseline) sowie das zweiseitige
95-%-Bootstrap-Konfidenzintervall über alle gemeinsamen Fragen und optional
getrennt für den Testteil aus einer Split-JSON-Datei.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import random
from pathlib import Path
from typing import TextIO

DEFAULT_DRAWS = 10_000
DEFAULT_SEED = 20261130


def _open_text(path: Path) -> TextIO:
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", newline="")
    return path.open("r", encoding="utf-8", newline="")


def load_scores(path: Path, score_col: str = "combined") -> dict[str, float]:
    """Lädt Punktzahlen je Frage aus einer CSV- oder CSV.GZ-Datei."""
    scores: dict[str, float] = {}
    with _open_text(path) as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"Leere CSV-Datei: {path}")
        id_col = next(
            (c for c in ("question_id", "frage_id", "id") if c in reader.fieldnames),
            None,
        )
        if id_col is None:
            raise ValueError(f"Keine ID-Spalte (question_id/frage_id/id) in {path}")
        if score_col not in reader.fieldnames:
            raise ValueError(f"Spalte '{score_col}' fehlt in {path}")
        for row in reader:
            raw = (row.get(score_col) or "").strip()
            if raw == "":
                continue
            scores[row[id_col].strip()] = float(raw)
    return scores


def paired_bootstrap(
    diffs: list[float],
    draws: int = DEFAULT_DRAWS,
    seed: int = DEFAULT_SEED,
) -> dict[str, object]:
    """Berechnet Mittelwert, 95-%-Bootstrap-KI sowie besser/gleich/schlechter."""
    if not diffs:
        raise ValueError("Keine gemeinsamen Fragen für den gepaarten Vergleich.")
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(draws))
    mean = sum(diffs) / n
    lo = means[int(0.025 * draws)]
    hi = means[int(0.975 * draws)]
    return {
        "n": n,
        "gewinn": round(mean, 1),
        "ki95": [round(lo, 1), round(hi, 1)],
        "besser": sum(1 for d in diffs if d > 0),
        "gleich": sum(1 for d in diffs if d == 0),
        "schlechter": sum(1 for d in diffs if d < 0),
    }


def compare_runs(
    baseline_scores: dict[str, float],
    treatment_scores: dict[str, float],
    split: dict[str, str] | None = None,
    draws: int = DEFAULT_DRAWS,
    seed: int = DEFAULT_SEED,
) -> dict[str, object]:
    common = sorted(baseline_scores.keys() & treatment_scores.keys())
    all_diffs = [treatment_scores[q] - baseline_scores[q] for q in common]
    result: dict[str, object] = {"alle": paired_bootstrap(all_diffs, draws=draws, seed=seed)}
    if split is not None:
        test_diffs = [
            treatment_scores[q] - baseline_scores[q]
            for q in common
            if split.get(q) == "test"
        ]
        if test_diffs:
            result["test"] = paired_bootstrap(test_diffs, draws=draws, seed=seed)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True, help="CSV(.gz) des Laufs ohne Suchindex")
    parser.add_argument("--treatment", type=Path, required=True, help="CSV(.gz) des Laufs mit InnerLayer")
    parser.add_argument("--split", type=Path, default=None, help="Optional: split_dev_test.json")
    parser.add_argument("--score-col", default="combined", help="Spaltenname für die Kennzahl (Standard: combined)")
    parser.add_argument("--draws", type=int, default=DEFAULT_DRAWS, help="Anzahl Bootstrap-Ziehungen")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Zufalls-Seed")
    args = parser.parse_args()

    baseline = load_scores(args.baseline, score_col=args.score_col)
    treatment = load_scores(args.treatment, score_col=args.score_col)
    split = json.loads(args.split.read_text(encoding="utf-8")) if args.split else None
    result = compare_runs(baseline, treatment, split=split, draws=args.draws, seed=args.seed)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
