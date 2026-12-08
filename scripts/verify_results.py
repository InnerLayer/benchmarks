"""Prüft Datenkonsistenz und Hygiene des öffentlichen Benchmark-Repositories."""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Zeichenketten, die in keinem öffentlichen Dokument auftauchen dürfen.
FORBIDDEN_PATTERNS = [
    re.compile(r"secondlayer", re.IGNORECASE),
    re.compile(r"bussiness-ug", re.IGNORECASE),
    re.compile(r"medcomplet", re.IGNORECASE),
    re.compile(r"obsidiyan", re.IGNORECASE),
    re.compile(r"/Users/[a-zA-Z0-9._-]+"),
    re.compile(r"austermann", re.IGNORECASE),
    re.compile(r"sk-[a-zA-Z0-9]{20,}"),
    re.compile(r"ghp_[a-zA-Z0-9]{20,}"),
]

TEXT_EXTENSIONS = {".md", ".json", ".csv", ".py", ".txt", ".yml", ".yaml"}


def check_hygiene(root: Path) -> list[str]:
    errors: list[str] = []
    self_path = Path(__file__).resolve()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_EXTENSIONS:
            continue
        if any(part.startswith(".") and part != ".gitignore" for part in path.relative_to(root).parts):
            continue
        if path.resolve() == self_path or path.name == "test_benchmarks_repo.py":
            continue
        text = path.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(text):
                errors.append(f"Hygiene-Verstoß ({pat.pattern}) in {path.relative_to(root)}")
    return errors


def check_enterpriserag_data(root: Path) -> list[str]:
    errors: list[str] = []
    erb_dir = root / "results" / "enterpriserag-bench"

    split = json.loads((erb_dir / "split_dev_test.json").read_text(encoding="utf-8"))
    dev_count = sum(1 for v in split.values() if v == "dev")
    test_count = sum(1 for v in split.values() if v == "test")
    if len(split) != 470 or dev_count != 188 or test_count != 282:
        errors.append(f"Unerwartete Split-Größen: total={len(split)}, dev={dev_count}, test={test_count}")

    with (erb_dir / "runs.csv").open(newline="", encoding="utf-8") as handle:
        runs = list(csv.DictReader(handle))
    run_names = {r["lauf"] for r in runs}
    if len(run_names) != len(runs):
        errors.append("Doppelte Laufnamen in runs.csv")
    for r in runs:
        if r["stand"] != "fest":
            errors.append(f"Nicht abgeschlossener Lauf in runs.csv: {r['lauf']} ({r['stand']})")

    paired = json.loads((erb_dir / "paired_gains.json").read_text(encoding="utf-8"))
    for entry in paired:
        for key in ("ohne", "mit"):
            if entry[key] not in run_names:
                errors.append(f"Verweis auf fehlenden Lauf in paired_gains.json: {entry[key]}")
        for scope in ("alle", "test"):
            block = entry[scope]
            total = block["besser"] + block["gleich"] + block["schlechter"]
            if total != block["n"]:
                errors.append(f"Summe stimmt nicht für {entry['modell']} ({scope}): {total} != {block['n']}")
            lo, hi = block["ki95"]
            if not (lo <= block["gewinn"] <= hi):
                errors.append(f"Gewinn außerhalb des 95-%-KI für {entry['modell']} ({scope})")

    costs = json.loads((erb_dir / "cost_and_effort.json").read_text(encoding="utf-8"))
    if len(costs.get("je_modell", [])) != 4:
        errors.append("cost_and_effort.json muss genau 4 Claude-Modelle enthalten")
    return errors


def check_german_retrieval_data(root: Path) -> list[str]:
    errors: list[str] = []
    de_dir = root / "results" / "german-retrieval"
    comp = json.loads((de_dir / "test_comparison.json").read_text(encoding="utf-8"))
    if len(comp.get("ergebnisse", [])) != 8:
        errors.append("test_comparison.json muss 8 Einträge (4 Datensätze x 2 Kennzahlen) enthalten")
    for row in comp["ergebnisse"]:
        lo, hi = row["ci95"]
        if not (lo <= row["differenz"] <= hi):
            errors.append(f"Differenz außerhalb ci95 in {row['satz']} {row['mass']}")
    ref = json.loads((de_dir / "mteb_reference.json").read_text(encoding="utf-8"))
    if not ref.get("werte"):
        errors.append("mteb_reference.json enthält keine Referenzwerte")
    return errors


def main() -> int:
    errors = []
    errors.extend(check_hygiene(ROOT))
    errors.extend(check_enterpriserag_data(ROOT))
    errors.extend(check_german_retrieval_data(ROOT))
    if errors:
        for err in errors:
            print(f"FEHLER: {err}", file=sys.stderr)
        return 1
    print("OK: Alle Konsistenz- und Hygieneprüfungen bestanden.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
