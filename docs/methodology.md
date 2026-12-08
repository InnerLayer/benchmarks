# Methodik und Evaluationsprotokoll

Dieses Dokument beschreibt, nach welchen Regeln InnerLayer Such- und Agenten-Benchmarks plant, misst und statistisch auswertet. Ziel ist es, systematische Verzerrungen (Überanpassung auf Testfragen, unkorrigiertes Mehrfachtesten, unfaire Baselines) auszuschließen.

## 1. Vorab festgelegte Regeln

Vor dem ersten Blick auf einen Testsatz werden festgehalten:

- **Hauptkennzahl und Nebenkennzahlen:** Für reines Retrieval `Recall@5` (Anteil gefundener Gold-Dokumente in den ersten 5 Treffern, die an das Sprachmodell übergeben werden) und `nDCG@10`. Für End-to-End-Agentenläufe auf EnterpriseRAG-Bench der kombinierte Gesamtwert (`combined`, 0 bis 100) sowie `correctness`, `completeness` und Dokument-`recall`.
- **Geplante Vergleiche:** Derselbe Agent ohne Suchindex (`grep` + Dateilesen) gegen denselben Agenten mit InnerLayer; beim reinen Retrieval InnerLayer gegen BM25 allein und gegen dichte Vektorsuche allein aus derselben Installation.
- **Konfiguration:** Alle Parameter (z. B. Stichwortgewicht, Nachsortierung, Trefferanzahl) werden ausschließlich auf Entwicklungsdaten (`dev`) gewählt und vor der einmaligen Testmessung eingefroren.

## 2. Trennung von Entwicklungs- und Testdaten

### EnterpriseRAG-Bench (500 Fragen)

Die 470 Fragen mit zugeordneten Gold-Dokumenten sind in [results/enterpriserag-bench/split_dev_test.json](../results/enterpriserag-bench/split_dev_test.json) fest aufgeteilt:

- **dev (188 Fragen, 40 %):** Ausschließlich für die Auswahl der Suchparameter (Versionen v1, v2, v3).
- **test (282 Fragen, 60 %):** Eingefroren für die abschließende Messung. Hauptzahl aller gepaarten Vergleiche ist der Gewinn auf `test`.
- **Außerhalb der Teilung (30 Fragen):** 20 Fragen vom Typ `info_not_found` und 10 vom Typ `high_level`, die keine Gold-Dokument-IDs besitzen. Sie fließen in den Gesamtwert über alle 500 Fragen ein, nicht in den Testteil.

### Deutsche Retrieval-Datensätze

- **Entwicklungsdaten:** `GermanDPR-dev` (1.000 Fragen aus dem Trainingsteil ohne Überschneidung mit dem Testteil) sowie interne Entwicklungssätze. Die Entscheidungsregel für das Stichwortgewicht (kleinste Rangsumme über die Entwicklungssätze) wurde vor der Auswertung festgeschrieben.
- **Testdaten:** `GermanGovServiceRetrieval` (356 Fragen), `GermanDPR` Test (1.025 Fragen), `MIRACL-de HardNegatives` (305 Fragen) und `EnterpriseRAG-5k` (470 Fragen, 5.000 Dokumente). Jeder Testsatz wurde nach der Parameterwahl genau einmal gemessen.

## 3. Richteraufbau auf EnterpriseRAG-Bench

Für unsere internen Läufe bewertet ein fester zweistufiger Richter jede Antwort gegen die Gold-Antwort und die Gold-Fakten des Benchmarks:

1. **Erstprüfung:** Claude Haiku 5.5 prüft Korrektheit und Vollständigkeit.
2. **Nachprüfung:** Jedes Nein-Urteil prüft Claude Opus 5.5 erneut.

Dieselbe Richterlogik gilt identisch für alle Modelle (Claude, GPT, Qwen, Copilot Studio) und für beide Bedingungen (ohne und mit InnerLayer).

### Bekannte Grenzen des internen Richters

- **Claude bewertet Claude:** Bei Claude-Agenten stammt der Richter aus derselben Modellfamilie. Der gemessene Gewinn tritt jedoch in derselben Größenordnung bei GPT-6.2 Sol (+28,6 Punkte auf Test) und Copilot Studio (+26,5 Punkte auf Test) auf, bei denen kein Modellfamilien-Vorteil vorliegt.
- **Nachprüfung nur bei Nein:** Ja-Urteile prüft die zweite Stufe nicht nach. Die offizielle Auswertung durch Onyx nutzt ein anderes Richtermodell (GPT-5.4). Interne Punktzahlen sind deshalb nicht direkt mit fremden Einträgen auf dem offiziellen Leaderboard gleichzusetzen.
- **Zeitüberschreitungen:** Läufe mit einem Zeitlimit von 15 Minuten je Frage werten Abbrüche im Gesamtwert als 0 Punkte. Im gepaarten Vergleich fallen Fragen heraus, bei denen einer der beiden Läufe kein Ergebnis lieferte. Das betrifft fast ausschließlich Läufe ohne Suchindex und wirkt für den Gewinn konservativ (macht den gemessenen Vorteil eher kleiner).
- **Eine Wiederholung je Lauf:** Agentenläufe enthalten eine stochastische Komponente durch das Sprachmodell; die Streuung über mehrfache Wiederholungen desselben Laufs ist noch nicht gemessen. Die reine Suche (Retrieval) ist deterministisch.

## 4. Statistische Absicherung

- **EnterpriseRAG-Bench (Agenten):** Gepaarter Bootstrap über die Differenzen je Frage (`mit - ohne`), **10.000 Ziehungen**, fester Seed `20261130`, zweiseitiges 95-%-Konfidenzintervall (2,5-%- und 97,5-%-Quantil). Zusätzlich melden wir Gewinne, Gleichstände und Verluste (`besser / gleich / schlechter`).
- **Reines Retrieval (Gewichtsvergleich):** Gepaarter Permutationstest mit **10.000 Durchläufen** (kleinster möglicher p-Wert: `0,0001`), Holm-Korrektur über alle vier Testsätze je Kennzahl (`Recall@5` und `nDCG@10`), dazu 95-%-Bootstrap-Konfidenzintervalle.

## 5. Besonderheiten bei reinen Retrieval-Datensätzen

- **Dokumentebene (MaxP):** Ein Dokument zählt an der Rangstelle seines bestbewerteten Textabschnitts. Das erlaubt faire Vergleiche zwischen Systemen mit unterschiedlicher Textzerlegung.
- **Spracheffekt bei EnterpriseRAG-5k:** Die Fragen im EnterpriseRAG-Bench sind englisch und wurden von einem Sprachmodell aus den Dokumenten erzeugt. Solche Fragen übernehmen häufig Wörter direkt aus dem Quelltext und begünstigen die Stichwortsuche (BM25). Auf deutschen Datensätzen mit menschlichen oder umformulierten Fragen verhält sich die Gewichtung umgekehrt.
- **Abweichung auf MIRACL-de:** Unsere BM25-Referenz trifft auf `GermanDPR` den veröffentlichten MTEB-Wert (`0,460` vs. `0,455`). Auf `MIRACL-de` liegen unsere Werte jedoch unter den veröffentlichten MTEB-Zahlen (BM25 `0,127` statt `0,175`; Embedding-Modell `0,508` statt `0,564`). Die Ursache ist noch nicht abschließend geklärt (vermutlich abweichende Tokenisierung im Vergleich zu `bm25s` und abweichende Query-Instruktion). Wir weisen diesen Befund explizit aus.

## 6. Quellen der Methodik

- Onyx & UC Berkeley: *EnterpriseRAG-Bench* ([arXiv:2605.05253](https://arxiv.org/abs/2605.05253), [GitHub](https://github.com/onyx-dot-app/EnterpriseRAG-Bench), [HuggingFace-Leaderboard](https://huggingface.co/spaces/onyx-dot-app/EnterpriseRAG-Bench-Leaderboard))
- MTEB / MMTEB Benchmarks & Results ([github.com/embeddings-benchmark/mteb](https://github.com/embeddings-benchmark/mteb), [results](https://github.com/embeddings-benchmark/results))
- Statistische Signifikanztests im Information Retrieval: Urbano et al. (2019, [arXiv:1905.11096](https://arxiv.org/abs/1905.11096)); Otero et al. (2025, [arXiv:2501.03930](https://arxiv.org/abs/2501.03930))
- Grenzen von LLM-as-a-Judge: Clarke & Dietz (2024, [arXiv:2412.17156](https://arxiv.org/abs/2412.17156)); Dietz et al. (2025, [arXiv:2504.19076](https://arxiv.org/abs/2504.19076))
