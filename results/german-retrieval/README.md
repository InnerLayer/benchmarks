# Öffentliche Retrieval-Benchmarks (Deutsch und EnterpriseRAG-5k)

Diese Auswertung misst die reine Suchqualität von InnerLayer **ohne Sprachmodell** auf drei öffentlichen deutschen Retrieval-Datensätzen sowie einer 5.000-Dokumente-Teilmenge von EnterpriseRAG-Bench. Alle Kennzahlen werden auf Dokumentebene berechnet (MaxP: ein Dokument zählt an der Rangstelle seines besten Abschnitts).

## 1. Einmaliger Testvergleich: Stichwortgewicht 0,1 gegen 1,0

Die Gewichtung der Stichwortsuche (BM25) im hybriden Mischen wurde ausschließlich auf Entwicklungsdaten (`GermanDPR-dev` und interne Entwicklungssätze) nach einer vorab festgelegten Rangsummen-Regel auf `0,1` statt `1,0` gesetzt und anschließend genau einmal auf vier Testsätzen geprüft. Datenquelle: [`test_comparison.json`](test_comparison.json).

| Testsatz | Fragen | Kennzahl | Gewicht 1,0 | Gewicht 0,1 | Differenz (Pp., 95-%-KI) | p nach Holm |
|---|---:|---|---:|---:|---:|---:|
| GermanGovServiceRetrieval | 356 | Recall@5 | 0,916 | **0,983** | +6,7 (+3,9 bis +9,6) | < 0,001 |
| | | nDCG@10 | 0,786 | **0,842** | +5,6 (+3,4 bis +8,0) | < 0,001 |
| GermanDPR | 1.025 | Recall@5 | 0,859 | **0,962** | +10,3 (+8,3 bis +12,4) | < 0,001 |
| | | nDCG@10 | 0,682 | **0,820** | +13,8 (+12,3 bis +15,4) | < 0,001 |
| MIRACL-de (HardNegatives) | 305 | Recall@5 | 0,362 | **0,490** | +12,8 (+8,9 bis +16,8) | < 0,001 |
| | | nDCG@10 | 0,389 | **0,513** | +12,4 (+9,4 bis +15,4) | < 0,001 |
| EnterpriseRAG-5k (englisch) | 470 | Recall@5 | **0,900** | 0,854 | -4,6 (-6,8 bis -2,6) | < 0,001 |
| | | nDCG@10 | **0,879** | 0,823 | -5,5 (-7,2 bis -3,9) | < 0,001 |

Statistik: gepaarter Permutationstest mit 10.000 Durchläufen (kleinster möglicher Wert `p = 0,0001`), Holm-Korrektur über alle vier Testsätze je Kennzahl (`p_holm = 0,0004`).

**Kernerkenntnis:** Auf den drei deutschen Datensätzen steigert Gewicht `0,1` den Recall@5 um +6,7 bis +12,8 Prozentpunkte. Auf dem englischen, KI-generierten Datensatz EnterpriseRAG-5k fällt Recall@5 dagegen um 4,6 Prozentpunkte, weil KI-generierte Fragen häufig exakte Begriffe aus dem Quelltext übernehmen und BM25 begünstigen.

## 2. Grundlinie (Gewicht 1,0) und MTEB-Referenzwerte

Vergleich von InnerLayer (hybride Grundlinie), reinem BM25 und reiner Bedeutungssuche (`microsoft/harrier-oss-v1-0.6b`) aus derselben Installation neben veröffentlichten MTEB-Referenzwerten ([`mteb_reference.json`](mteb_reference.json), abgerufen aus `embeddings-benchmark/results` am 20.11.2026):

| Datensatz | InnerLayer (1,0) nDCG@10 | Nur Stichwort (BM25) | Nur Bedeutung (`harrier-0.6b`) | Veröffentlicht (MTEB) |
|---|---:|---:|---:|---|
| GermanGovServiceRetrieval | 0,786 | 0,694 | 0,845 | `mE5-large`: 0,871 |
| GermanDPR | 0,682 | 0,460 | 0,834 | `BM25`: 0,455, `harrier-0.6b`: 0,808, `mE5-large`: 0,829 |
| MIRACL-de (HardNegatives) | 0,389 | 0,127 | 0,508 | `BM25`: 0,175, `harrier-0.6b`: 0,564, `bge-m3`: 0,576 |
| EnterpriseRAG-5k (englisch) | 0,879 | 0,854 | 0,810 | Paper (511.962 Dokumente): BM25 68,4 %, Vektor 46,0 % Document Recall |

## 3. Latenz und Hardware

Gemessen auf einem **Apple M5 (10 Kerne, 16 GB RAM, reine CPU-Ausführung, Batchgröße 1)**:

- **Warme Suche:** Median (`p50`) rund **81 ms**, `p95` **100 bis 131 ms**.
- **Kaltstart (erster Aufruf mit Laden des Embedding-Modells):** 3,7 bis 6,8 s.
- **Reine Stichwortsuche (BM25):** unter 1 ms.

## 4. Bekannte Grenzen und offene Punkte

- **Abweichung auf MIRACL-de:** Auf `GermanDPR` stimmen unsere Referenzmessungen gut mit MTEB überein (BM25 `0,460` vs. `0,455`; `harrier-0.6b` `0,834` vs. `0,808`). Auf `MIRACL-de` liegen unsere Werte jedoch unter den veröffentlichten MTEB-Werten (`0,127` vs. `0,175` für BM25; `0,508` vs. `0,564` für `harrier-0.6b`). Die Ursache ist noch nicht abschließend geprüft (vermutlich abweichende Wortzerlegung gegenüber `bm25s` sowie eine auf Firmensuche zugeschnittene Query-Instruktion).
- **EnterpriseRAG-5k nicht direkt mit dem Vollkorpus vergleichbar:** Die 5.000-Dokumente-Teilmenge enthält alle Gold-Dokumente der 470 Fragen plus eine feste Zufallsauswahl und dient ausschließlich dem fairen relativen Vergleich zwischen BM25, Bedeutungssuche und InnerLayer auf CPU. Absolute Zahlen stehen nicht neben den 511.962-Dokumente-Zahlen des Papers.

## 5. Dateien in diesem Ordner

| Datei | Inhalt |
|---|---|
| [`test_comparison.json`](test_comparison.json) | Vollständige Ergebnisse des gepaarten Permutationstests mit Holm-Korrektur und 95-%-Intervallen |
| [`mteb_reference.json`](mteb_reference.json) | Veröffentlichte MTEB-Referenzwerte inklusive Modell-Revision und `mteb`-Version |
