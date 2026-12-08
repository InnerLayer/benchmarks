# InnerLayer Benchmarks

Dieses Repository dokumentiert das Messprotokoll, die Auswertungen und die Reproduktionsanleitung für die Such- und Wissensschicht **InnerLayer**. Alle Ergebnisse stammen aus festgelegten Messläufen mit dokumentierter Trennung von Entwicklungs- und Testdaten sowie gepaarten statistischen Tests.

## Kennzeichnung des aktuellen Stands (08.12.2026)

> **Wichtiger Hinweis zu EnterpriseRAG-Bench:** Die hier veröffentlichten Läufe auf dem öffentlichen [EnterpriseRAG-Bench](https://github.com/onyx-dot-app/EnterpriseRAG-Bench) sind **intern gemessen** (Richter: Claude Haiku 5.5 mit Nachprüfung jedes Nein durch Claude Opus 5.5). Die offizielle Bewertung und Veröffentlichung auf dem [Onyx HuggingFace-Leaderboard](https://huggingface.co/spaces/onyx-dot-app/EnterpriseRAG-Bench-Leaderboard) (letztes Space-Update: 02.12.2026, 47 gelistete Systeme) steht noch aus. Bis zur Veröffentlichung dort führen wir keinen offiziellen Rang auf der externen Rangliste.

## Kernergebnisse: EnterpriseRAG-Bench (gepaarter Vergleich)

Auf dem EnterpriseRAG-Bench (511.962 Dokumente aus 9 Unternehmensquellen, 500 Fragen) vergleichen wir jedes Sprachmodell **ohne Suchindex** (Agent mit `grep` und Dateilesen) gegen **dasselbe Modell mit InnerLayer v3** (`search` + `get`). Hauptkennzahl ist der Gewinn auf dem unabhängigen **Testteil** (282 Fragen), auf dem keine Einstellung der Suche vorgenommen wurde.

| Modell (Agent) | Testteil: Gewinn (95-%-KI) | Fragen (Test) | Besser / Gleich / Schlechter | Alle Fragen: Gewinn (95-%-KI) | Score v3 (alle 500) |
|---|---:|---:|---:|---:|---:|
| Claude Haiku 5.5 | **+32,2** (25,6 bis 38,9) | 282 | 123 / 135 / 24 | +30,8 (26,0 bis 35,6) | 80,5 |
| GPT-6.2 Sol | **+28,6** (22,6 bis 34,6) | 255 | 99 / 136 / 20 | +27,0 (22,8 bis 31,5) | 83,2 |
| Claude Sonnet 5.5 | **+24,6** (18,4 bis 30,7) | 282 | 94 / 170 / 18 | +27,4 (23,0 bis 31,9) | 85,1 |
| Claude Opus 5.5 | **+24,5** (18,6 bis 30,6) | 280 | 93 / 170 / 17 | +24,5 (20,2 bis 28,7) | 89,7 |
| Claude Fable 5.2 | **+20,2** (14,3 bis 26,1) | 275 | 83 / 173 / 19 | +21,0 (16,6 bis 25,3) | 90,5 |
| Copilot Studio (GPT-6 Luna Think) | **+26,5** (12,9 bis 41,0) | 32 | 13 / 16 / 3 | +24,9 (12,6 bis 37,2), n = 50 | 75,2 (n = 50) |

Alle sechs 95-%-Konfidenzintervalle liegen klar über Null (gepaarter Bootstrap, 10.000 Ziehungen, Seed `20261130`).

### Qualität je Dollar (Claude-Modelle)

Mit InnerLayer erreichen kleinere Modelle eine höhere Antwortqualität als große Modelle ohne Suchindex bei einem Bruchteil der Token-Kosten (gemessene API-Tokens mal Listenpreis, Stand 01.12.2026, ohne Hardwarekosten für den lokalen Suchindex):

- **Claude Haiku 5.5 mit InnerLayer v3** erreicht auf denselben 490 Fragen **80,7 Punkte** für **0,0089 bis 0,0127 USD** je Frage.
- **Claude Fable 5.2 ohne Suchindex** erreicht auf denselben 490 Fragen **69,9 Punkte** für **1,7087 USD** je Frage (mindestens **134,5-mal teurer**).

Alle Details, vollständige Läufe und Grenzen der Messung stehen in [results/enterpriserag-bench/README.md](results/enterpriserag-bench/README.md).

## Kernergebnisse: Öffentliche deutsche Retrieval-Benchmarks

Auf drei öffentlichen deutschen Datensätzen aus dem MTEB-Umfeld sowie einer 5.000-Dokumente-Teilmenge von EnterpriseRAG misst InnerLayer reines Retrieval ohne Sprachmodell (Dokumentebene, MaxP). Die Stichwortgewichtung wurde vorab auf Entwicklungsdaten festgelegt (0,1 statt 1,0) und genau einmal auf den Testsätzen geprüft (gepaarter Permutationstest, 10.000 Durchläufe, Holm-Korrektur):

| Testsatz | Fragen | Recall@5 (Gewicht 1,0 -> 0,1) | nDCG@10 (Gewicht 1,0 -> 0,1) | p nach Holm |
|---|---:|---:|---:|---:|
| GermanGovServiceRetrieval | 356 | 0,916 -> **0,983** (+6,7 Pp.) | 0,786 -> **0,842** (+5,6 Pp.) | < 0,001 |
| GermanDPR | 1.025 | 0,859 -> **0,962** (+10,3 Pp.) | 0,682 -> **0,820** (+13,8 Pp.) | < 0,001 |
| MIRACL-de (HardNegatives) | 305 | 0,362 -> **0,490** (+12,8 Pp.) | 0,389 -> **0,513** (+12,4 Pp.) | < 0,001 |
| EnterpriseRAG-5k (englisch) | 470 | 0,900 -> **0,854** (-4,6 Pp.) | 0,879 -> **0,823** (-5,5 Pp.) | < 0,001 |

Der Vergleich zeigt klar: Das niedrige Stichwortgewicht (0,1) steigert die Trefferquote auf deutschen Datensätzen deutlich, senkt sie aber auf englischen, KI-generierten Fragen (EnterpriseRAG-5k). Vollständige Auswertung inkl. MTEB-Referenzwerten und offenem Befund zu MIRACL-de in [results/german-retrieval/README.md](results/german-retrieval/README.md).

## Aufbau des Repositories

| Pfad | Inhalt |
|---|---|
| [docs/methodology.md](docs/methodology.md) | Evaluationsprotokoll, dev/test-Trennung, Statistik, Richteraufbau und bekannte Grenzen |
| [docs/reproduction.md](docs/reproduction.md) | Anleitung zum Prüfen der Zahlen, Ausführen der Skripte und Nachrechnen eigener Läufe |
| [results/enterpriserag-bench/](results/enterpriserag-bench/README.md) | Ergebnisse, `runs.csv`, `paired_gains.json`, `cost_and_effort.json`, `split_dev_test.json` |
| [results/german-retrieval/](results/german-retrieval/README.md) | Deutsche MTEB-Retrieval-Ergebnisse, `test_comparison.json`, `mteb_reference.json` |
| [scripts/](scripts/) | Skripte zur Bootstrap-Berechnung (`bootstrap_paired.py`) und Konsistenzprüfung (`verify_results.py`) |
| [tests/](tests/) | Automatisierte Tests für Datenkonsistenz und Hygiene |

## Was bewusst privat bleibt

Dieses Repository veröffentlicht Methodik, aggregierte Messwerte, die öffentliche dev/test-Teilung sowie Auswertungsskripte. Strikt privat bleiben:

- der Quellcode des produktiven Suchservers,
- interne synthetische Firmenbestände und Pilotdaten von Kunden,
- die 80 privaten Prüffragen der offiziellen Onyx-Einreichung,
- unvollständige oder vorläufige Messläufe.

## Nächste Schritte (Roadmap)

1. **EnterpriseRAG-Bench (Onyx):** Offizielle Auswertung durch Onyx auf dem HuggingFace-Leaderboard ergänzen, sobald der Eintrag live ist.
2. **T2-RAGBench:** Reines Retrieval auf Finanzberichten mit Fließtext und Tabellen (CC BY 4.0, Einreichung per Mail an die Universität Hamburg).
3. **Weitere MTEB(deu, v1)-Aufgaben und ViDoRe V3.1 (deutsche Fragen):** Ausbau der öffentlichen deutschen Retrieval-Vergleiche.

## Lizenz

Skripte und Dokumentation in diesem Repository stehen unter der [MIT-Lizenz](LICENSE). Die jeweiligen Benchmark-Datensätze unterliegen den Lizenzen ihrer Herausgeber (MIT für EnterpriseRAG-Bench und GermanGovServiceRetrieval, CC BY 4.0 für GermanDPR, CC BY-SA 4.0 für MIRACL-de in `mteb`).
