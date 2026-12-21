# InnerLayer Benchmarks

**[InnerLayer | Team & Entwicklung](https://github.com/orgs/InnerLayer/projects/2)**

**Bis zu +32 Punkte bessere Antworten, bis zu 67 % weniger Tool-Aufrufe, bis zu 2,7-mal schneller und über 70 % weniger Tokens.**

InnerLayer ist die lokale Wissensschicht für Unternehmen. Dieses Repository dokumentiert die Messungen auf dem öffentlichen **EnterpriseRAG-Bench** (Onyx: 511.962 Dokumente aus 9 Unternehmensquellen wie Slack, Gmail, Drive, Jira, Confluence, GitHub und 500 Fragen) sowie auf deutschen Retrieval-Benchmarks.

## Warum InnerLayer den Unterschied macht

Wir vergleichen jedes Sprachmodell im **gepaarten Test** auf denselben 500 Fragen: einmal als Agent **ohne Suchindex** (`grep` und Dateilesen) und einmal **mit InnerLayer v3**.

- **Deutlich bessere Ergebnisse:** +20,2 bis +32,2 Punkte auf dem unabhängigen Testteil (282 Fragen). Alle 95-%-Konfidenzintervalle liegen klar über Null.
- **Weniger Tool-Aufrufe:** 42 bis 67 % weniger Schritte, bis die richtige Quelle gefunden ist (Sonnet: 3 statt 9 Aufrufe).
- **Schnellere Antworten:** Bis zu 2,7-mal kürzere Antwortzeit (Opus: 20 s statt 54 s; Haiku: 16 s statt 32 s).
- **Drastisch weniger Tokens und Kosten:** 70 bis 83 % weniger gelesene Tokens. **Claude Haiku 5.5 mit InnerLayer** erreicht **80,7 Punkte** für rund 1 Cent je Frage und schlägt damit **Claude Fable 5.2 ohne Suche** (69,9 Punkte, 1,71 USD je Frage) bei **über 134-mal geringeren Token-Kosten**.

## EnterpriseRAG-Bench im Überblick

| Modell | Punkte (ohne -> mit) | Gewinn Testteil (95-%-KI) | Tool-Aufrufe (Median) | Zeit je Frage (Median) | Tokens (Median) |
|---|---:|---:|---:|---:|---:|
| **Claude Fable 5.2** | 68,5 -> **90,5** | **+20,2** (14,3 bis 26,1) | 9,5 -> **5,5** (-42 %) | 26,2 s -> **24,1 s** | 137k -> **40k** (-70 %) |
| **Claude Opus 5.5** | 64,7 -> **89,7** | **+24,5** (18,6 bis 30,6) | 10,0 -> **4,0** (-60 %) | 54,1 s -> **20,0 s** | 179k -> **31k** (-83 %) |
| **Claude Sonnet 5.5** | 57,7 -> **85,1** | **+24,6** (18,4 bis 30,7) | 9,0 -> **3,0** (-67 %) | 26,1 s -> **18,1 s** | 117k -> **30k** (-75 %) |
| **GPT-6.2 Sol** | 57,7 -> **83,2** | **+28,6** (22,6 bis 34,6) | 23,0 -> **8,0** (-65 %) | 80,1 s -> **30,1 s** | 350k -> **163k** (-54 %) |
| **Claude Haiku 5.5** | 49,6 -> **80,5** | **+32,2** (25,6 bis 38,9) | 14,0 -> **6,5** (-54 %) | 32,1 s -> **16,1 s** | 297k -> **62k** (-79 %) |

*Copilot Studio (GPT-6 Luna Think, 50 Fragen) steigt von 50,3 auf **75,2** (+26,5 auf dem Testteil). Aufwandswerte (Tool-Aufrufe, Zeit, Tokens) sind gepaarte Mediane (Haiku/Sonnet n = 500, Fable n = 184, Opus n = 100, GPT-6.2 Sol n = 77).*

> **Messstand (08.12.2026):** Die EnterpriseRAG-Bench-Läufe sind intern gemessen (Richter: Claude Haiku 5.5, jedes Nein geprüft durch Claude Opus 5.5). Die offizielle Veröffentlichung durch Onyx auf dem [HuggingFace-Leaderboard](https://huggingface.co/spaces/onyx-dot-app/EnterpriseRAG-Bench-Leaderboard) steht noch aus.

## Deutsche Retrieval-Benchmarks (ohne Sprachmodell)

Auf öffentlichen deutschen Datensätzen (MTEB) erreicht InnerLayer auf CPU (Apple M5, warm `p50` ~81 ms) bis zu **98,3 % Recall@5** (`GermanGovServiceRetrieval`) und **96,2 % Recall@5** (`GermanDPR`). Alle Werte und Grenzen stehen in [results/german-retrieval/README.md](results/german-retrieval/README.md).

## Vertiefung und Nachprüfung

- **Alle EnterpriseRAG-Daten und Kostenvergleiche:** [results/enterpriserag-bench/README.md](results/enterpriserag-bench/README.md)
- **Methodik, dev/test-Trennung und Grenzen:** [docs/methodology.md](docs/methodology.md)
- **Reproduktionsanleitung und Prüfskripte:** [docs/reproduction.md](docs/reproduction.md), [scripts/](scripts/)

Skripte und Dokumentation stehen unter der [MIT-Lizenz](LICENSE). Der Quellcode des Suchservers und interne Firmenbestände bleiben privat.
