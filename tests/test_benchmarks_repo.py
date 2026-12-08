"""Automatisierte Tests für Datenintegrität, Bootstrap-Rechnung und Hygiene."""

from __future__ import annotations

import csv
from pathlib import Path

from scripts.bootstrap_paired import compare_runs, load_scores, paired_bootstrap
from scripts.verify_results import (
    ROOT,
    check_enterpriserag_data,
    check_german_retrieval_data,
    check_hygiene,
)


def test_hygiene_clean() -> None:
    assert check_hygiene(ROOT) == []


def test_enterpriserag_consistency() -> None:
    assert check_enterpriserag_data(ROOT) == []


def test_german_retrieval_consistency() -> None:
    assert check_german_retrieval_data(ROOT) == []


def test_paired_bootstrap_deterministic(tmp_path: Path) -> None:
    base_csv = tmp_path / "base.csv"
    treat_csv = tmp_path / "treat.csv"
    with base_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "combined"])
        w.writerow(["q1", "0"])
        w.writerow(["q2", "50"])
        w.writerow(["q3", "100"])
    with treat_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "combined"])
        w.writerow(["q1", "100"])
        w.writerow(["q2", "100"])
        w.writerow(["q3", "100"])

    base = load_scores(base_csv)
    treat = load_scores(treat_csv)
    res = compare_runs(base, treat, split={"q1": "test", "q2": "test", "q3": "dev"}, draws=500, seed=42)
    assert res["alle"]["n"] == 3
    assert res["alle"]["gewinn"] == 50.0
    assert res["alle"]["besser"] == 2
    assert res["alle"]["gleich"] == 1
    assert res["alle"]["schlechter"] == 0
    assert res["test"]["n"] == 2
    assert res["test"]["gewinn"] == 75.0


def test_paired_bootstrap_empty_raises() -> None:
    try:
        paired_bootstrap([])
    except ValueError:
        return
    raise AssertionError("Leere Differenzenliste muss ValueError auslösen.")
