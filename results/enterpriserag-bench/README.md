# EnterpriseRAG-Bench: Ergebnisse (Stand 08.12.2026)

> **Kennzeichnung:** Alle hier gezeigten Läufe sind **intern gemessen** (Richter: Claude Haiku 5.5, jedes Nein geprüft durch Claude Opus 5.5). Die Veröffentlichung auf dem offiziellen [Onyx HuggingFace-Leaderboard](https://huggingface.co/spaces/onyx-dot-app/EnterpriseRAG-Bench-Leaderboard) steht am 08.12.2026 noch aus (letztes Space-Update dort: 02.12.2026).

## 1. Gepaarter Vergleich: Agent ohne vs. mit InnerLayer v3

Gegner ist derselbe Agent mit `grep` und Dateilesen auf denselben 511.962 Dokumenten (ohne Suchindex). Hauptzahl ist der **Testteil** (282 Fragen, keine Parametereinstellung). Datenquelle: [`paired_gains.json`](paired_gains.json).

| Modell (Agent) | Testteil: Gewinn (95-%-KI) | Fragen (Test) | Besser / Gleich / Schlechter (Test) | Alle Fragen: Gewinn (95-%-KI) | Fragen (Alle) |
|---|---:|---:|---:|---:|---:|
| Claude Haiku 5.5 | **+32,2** (25,6 bis 38,9) | 282 | 123 / 135 / 24 | +30,8 (26,0 bis 35,6) | 500 |
| GPT-6.2 Sol | **+28,6** (22,6 bis 34,6) | 255 | 99 / 136 / 20 | +27,0 (22,8 bis 31,5) | 452 |
| Claude Sonnet 5.5 | **+24,6** (18,4 bis 30,7) | 282 | 94 / 170 / 18 | +27,4 (23,0 bis 31,9) | 500 |
| Claude Opus 5.5 | **+24,5** (18,6 bis 30,6) | 280 | 93 / 170 / 17 | +24,5 (20,2 bis 28,7) | 495 |
| Claude Fable 5.2 | **+20,2** (14,3 bis 26,1) | 275 | 83 / 173 / 19 | +21,0 (16,6 bis 25,3) | 490 |
| Copilot Studio (GPT-6 Luna Think) | **+26,5** (12,9 bis 41,0) | 32 | 13 / 16 / 3 | +24,9 (12,6 bis 37,2) | 50 |

Alle Konfidenzintervalle stammen aus einem gepaarten Bootstrap (10.000 Ziehungen, Seed `20261130`). Kein Intervall berührt die Null.

## 2. Abgeschlossene Einzelläufe (Gesamtwert `combined`, 0 bis 100)

Alle vollständig abgeschlossenen Läufe (`stand = fest`) stehen in [`runs.csv`](runs.csv).

| Modell (Agent) | Ohne Suchindex (alle) | InnerLayer v1 (alle) | InnerLayer v3 (alle) | InnerLayer v3 (Testteil) | Dokument-Recall v3 (alle) |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 68,5 | 87,2 | **90,5** | 88,6 | 93,1 % |
| Claude Opus 5.5 | 64,7 | 81,7 (v2: 85,1) | **89,7** | 87,8 | 91,5 % |
| Claude Sonnet 5.5 | 57,7 | 75,6 | **85,1** | 83,1 | 86,1 % |
| GPT-6.2 Sol | 57,7 | n/a | **83,2** | 80,1 | 87,1 % |
| GPT-6.1 Terra | n/a | 77,0 | **83,0** | 80,0 | 86,8 % |
| Qwen 3.8 27B (lokal, Ollama) | n/a | n/a | **80,7** | 80,6 | 82,6 % |
| Claude Haiku 5.5 | 49,6 | 69,8 | **80,5** | 79,4 | 82,0 % |
| GPT-6 Luna | n/a | n/a | **72,7** | 70,1 | 76,2 % |

*Hinweis zu Copilot Studio:* Lief im Testchat (Modell GPT-6 Luna Think) auf einer festen Auswahl von 50 Fragen (davon 32 im Testteil): mit InnerLayer **75,2** (Testteil 71,5), ohne Suchindex **50,3** (Testteil 44,9).

*Hinweis zu GPT-6.2 Sol v3:* 24 von 500 Fragen liefen ins Zeitlimit und zählen im Gesamtwert (83,2) als 0 Punkte.

## 3. Qualität je Dollar (Claude API, Stand 01.12.2026)

Gemessene Tokens je Frage mal offizieller API-Listenpreis (global, ohne Batch-Rabatt, 1-Stunden-Cache-Schreibpreis berücksichtigt), gepaart je Modell. Datenquelle: [`cost_and_effort.json`](cost_and_effort.json).

| Modell | Fragen (gepaart) | Punkte ohne | Punkte mit v3 | USD je Frage ohne | USD je Frage mit v3 |
|---|---:|---:|---:|---:|---:|
| Claude Haiku 5.5 | 500 | 49,6 | **80,5** | 0,0265 bis 0,0981 | **0,0089 bis 0,0129** |
| Claude Sonnet 5.5 | 500 | 57,7 | **85,1** | 0,2285 | **0,1065** |
| Claude Opus 5.5 | 495 | 65,3 | **89,8** | 0,7508 | **0,2522** |
| Claude Fable 5.2 | 490 | 69,9 | **90,9** | 1,7087 | **0,6331** |

Bei Claude Haiku 5.5 gilt ein höherer Tarif ab 100.000 Prompt-Tokens je Anfrage; die Tabelle gibt deshalb eine konservative Spanne an. Rechenkosten für die lokale Suche auf eigener Hardware sind nicht eingerechnet.

**Direktvergleich kleines Modell mit InnerLayer gegen großes Modell ohne Suchindex (identische Fragen):**

- **Claude Haiku 5.5 mit InnerLayer** (80,7 Punkte, 0,0089 bis 0,0127 USD) schlägt **Claude Fable 5.2 ohne Suchindex** (69,9 Punkte, 1,7087 USD) auf denselben 490 Fragen bei mindestens **134,5-fach geringeren Token-Kosten**.
- **Claude Haiku 5.5 mit InnerLayer** (80,9 Punkte, 0,0089 bis 0,0129 USD) schlägt **Claude Opus 5.5 ohne Suchindex** (65,3 Punkte, 0,7508 USD) auf denselben 495 Fragen.

## 4. Einordnung zum öffentlichen Onyx-Leaderboard

Auf dem offiziellen EnterpriseRAG-Bench gibt es zwei öffentliche Ansichten (Abrufdatum: 08.12.2026):

1. **Übersichtsseite (`onyx.app/enterpriserag-bench`):** Zeigt eine Grafik mit 9 Basis-Systemen aus dem Paper (Werte von 24,9 für Open WebUI + Chroma bis 68,2 für OpenClaw).
2. **Vollständiges HuggingFace-Leaderboard (`onyx-dot-app/EnterpriseRAG-Bench-Leaderboard`, `data/final_display_data/leaderboard.csv`, letztes Update 02.12.2026):** Listet 47 Systeme von 24,89 bis 98,36 (Platz 10: Unblocked mit 88,53; Platz 1: codos.ai mit 98,36).

Da Onyx offiziell mit GPT-5.4 bewertet und unsere Läufe mit Claude Haiku 5.5 + Claude Opus 5.5 bewertet wurden, ordnen wir unsere internen Zahlen erst dann direkt in diese Rangliste ein, wenn die offizielle Auswertung durch Onyx auf dem HuggingFace-Space erschienen ist.

## 5. Dateien in diesem Ordner

| Datei | Inhalt |
|---|---|
| [`runs.csv`](runs.csv) | Alle abgeschlossenen Einzelläufe (`stand = fest`) mit Korrektheit, Vollständigkeit, `combined`, `recall_pct` und Testteil-Werten |
| [`paired_gains.json`](paired_gains.json) | Gepaarte Gewinne mit 95-%-Bootstrap-Intervallen (alle Fragen und Testteil) |
| [`cost_and_effort.json`](cost_and_effort.json) | Token-Kosten je Frage und Direktvergleiche für die vier Claude-Modelle |
| [`split_dev_test.json`](split_dev_test.json) | Feste Zuordnung der 470 Fragen mit Gold-Dokumenten zu `dev` (188) und `test` (282) |
