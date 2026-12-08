# Reproduktionsanleitung

Diese Anleitung beschreibt, wie sich die Zahlen in diesem Repository prüfen und wie sich gepaarte Bootstrap-Intervalle auf eigenen Bewertungsdateien nachrechnen lassen.

## Voraussetzungen

- Python 3.10 oder neuer
- Optional für die Test-Suite: `pytest`

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt
```

## 1. Datenkonsistenz und Hygiene prüfen

Das Skript `scripts/verify_results.py` prüft alle JSON- und CSV-Dateien unter `results/` auf innere Konsistenz (Split-Größen, Summen aus `besser + gleich + schlechter == n`, Monotonie der Konfidenzintervalle, eindeutige Laufnamen) und stellt sicher, dass keine internen Platzhalter oder verbotene Zeichenketten enthalten sind.

```bash
python3 scripts/verify_results.py
pytest -q
```

## 2. Gepaarte Bootstrap-Intervalle nachrechnen

Das Skript `scripts/bootstrap_paired.py` berechnet den gepaarten Gewinn (`mit - ohne`) samt 95-%-Bootstrap-Konfidenzintervall (10.000 Ziehungen, Seed `20261130`) für alle gemeinsamen Fragen sowie getrennt für den eingefrorenen Testteil aus `results/enterpriserag-bench/split_dev_test.json`.

### Eingabeformat (CSV je Lauf)

Für einen beliebigen eigenen Lauf genügen zwei CSV-Dateien mit mindestens den Spalten `question_id` (oder `id`) und `combined` (Wert von 0 bis 100):

```csv
question_id,combined
qst_0001,100.0
qst_0002,0.0
```

Aufruf:

```bash
python3 scripts/bootstrap_paired.py \
  --baseline pfad/zu/ohne_suchindex.csv \
  --treatment pfad/zu/mit_innerlayer.csv \
  --split results/enterpriserag-bench/split_dev_test.json
```

Das Skript unterstützt unkomprimierte `.csv`-Dateien sowie `.csv.gz`-Dateien.

## 3. Öffentliche Datensätze für eigene Läufe laden

### EnterpriseRAG-Bench (Onyx, MIT)

1. Repository und Datensatz laden:
   - Code und Auswertungsskripte: `https://github.com/onyx-dot-app/EnterpriseRAG-Bench`
   - Datensatz auf Hugging Face: `onyx-dot-app/EnterpriseRAG-Bench`
2. Die 470 Fragen mit Gold-Dokumenten lassen sich direkt gegen `results/enterpriserag-bench/split_dev_test.json` in `dev` (188) und `test` (282) teilen.
3. Offizielle Einreichung beim Betreiber (Onyx): Einreichweg und aktuelles Leaderboard stehen unter `https://onyx.app/enterpriserag-bench` und `https://huggingface.co/spaces/onyx-dot-app/EnterpriseRAG-Bench-Leaderboard`.

### Deutsche Retrieval-Datensätze (MTEB)

Die vier verwendeten öffentlichen Retrieval-Datensätze sind direkt über Hugging Face bzw. das Paket `mteb` verfügbar:

| Datensatz | Hugging Face ID | Lizenz |
|---|---|---|
| GermanGovServiceRetrieval | `mteb/GermanGovServiceRetrieval` | MIT |
| GermanDPR | `deepset/germandpr` | CC BY 4.0 |
| MIRACL-de (HardNegatives) | `mteb/miracl-hard-negatives` | CC BY-SA 4.0 |
| EnterpriseRAG-Bench | `onyx-dot-app/EnterpriseRAG-Bench` | MIT |

## 4. Transparenz zur Suchkonfiguration

- **EnterpriseRAG-Bench (englisch, InnerLayer v3):** `standard=30`, `voll_bis=10`, `stichwortgewicht=1.0`, `nachsortieren=20`, `nachsort_art=rrf`. Gewählt auf `dev` (188 Fragen), einmalig bestätigt auf `test` (282 Fragen).
- **Deutsche Retrieval-Datensätze (Gewichtsvergleich):** Dokumentebene (MaxP), Embedding-Modell `microsoft/harrier-oss-v1-0.6b`, Stichwortgewicht `0,1` gegen Grundlinie `1,0`. Latenz gemessen auf Apple M5 (10 Kerne, 16 GB RAM, nur CPU): warm `p50` rund 81 ms, `p95` 100 bis 131 ms, Kaltstart 3,7 bis 6,8 s (Modell-Ladezeit).
