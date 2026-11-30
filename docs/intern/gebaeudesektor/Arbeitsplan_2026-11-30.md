# Bestandsaufnahme und Umsetzung: Gebäudesektor V3

Stand: 30.11.2026. Interne Arbeitsnotiz, nicht Bestandteil des Quarto-Berichts.

## Beschlossener Ablauf

1. RaphaelDs gespeicherte Zustände Bestand_2024_v3red und Transition_2040_v3 als verbindliche Eingänge der Analyse verwenden; Originale unverändert lassen.
2. Typenflächen mit scenarios_v3.parquet verbinden, Strom-/PV-/PE-Summen direkt im Notebook rechnen und gegen gelieferte Kennwerte prüfen.
3. Dashboard auf genau diese Szenarien umstellen. Freiflächen-PV-Anteil als Allokation zeigen; Saldoangleichung von Übereinstimmung der Einzelgrößen unterscheiden.
4. Hauptkapitel und Ergebnisverweise synchronisieren; historische Reviews aus der Website entfernen.
5. Notebooks frisch ausführen, HTML und interaktive Regler prüfen. Kein Deployment.

## Bestandsaufnahme vor Umsetzung

| Datei | Letzter Git-Stand | Rolle |
|---|---|---|
| `Berechnungen/gebaeudesektormodell/archiv/2026-11-05/Gebaeudesektormodell.ipynb` | 2026-11-09 5d56e91 | Gebäudesektormodell: Daten, Rechnung und Grenzen {#sec-gebaeudesektormodell} |
| `Berechnungen/gebaeudesektormodell/archiv/2026-11-05/Internes_Kalibrierungsdashboard.ipynb` | 2026-11-09 5d56e91 | Interner Arbeitsstand {#sec-internes-dashboard} |
| `Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/00_Start.ipynb` | 2026-11-30 37c1ed0 | 00 – Start und Projektübersicht |
| `Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/01_Szenario.ipynb` | 2026-11-30 37c1ed0 | 01 – Szenario: Zustand erstellen, analysieren, speichern |
| `Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/02_Szenarienvergleich.ipynb` | 2026-11-30 37c1ed0 | 02 – Mehrszenarienvergleich gespeicherter Zustände |
| `Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/03_Flaechenstroeme.ipynb` | 2026-11-30 37c1ed0 | 03 – Flächenströme zwischen zwei gespeicherten Zuständen (mit Bestandsbilanz Neubau/Abriss) |
| `Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/04_Szenariolauf.ipynb` | 2026-11-30 37c1ed0 | 04 - Szenariolauf |
| `Berechnungen/gebaeudesektormodell/Gebaeudesektormodell_Analyse.ipynb` | 2026-11-20 fbedef7 | Gebäudesektormodell – Analyse und methodische Konsolidierung |
| `Berechnungen/gebaeudesektormodell/Internes_Kalibrierungsdashboard.ipynb` | 2026-11-20 fbedef7 | Gebäudesektormodell: Energiesystem und GFZ-Zielanalyse |
| `Berechnungen/gebaeudesektormodell/V3_Quellenabgleich.ipynb` | lokal neu | Building Sector V3: Quellenwechsel und Top-down-Abgleich {#sec-v3-abgleich} |
| `Berechnungen/gfz_at/GFZ_AT_Analyse.ipynb` | 2026-10-22 ca2d0a5 | GFZ-Verteilung Österreich – reproduzierbare Bundeslandhochrechnung |
| `Berechnungen/gfz_at/GFZ_AT_Analyse_Anhang.ipynb` | 2026-10-22 ca2d0a5 | Berechnung der österreichischen GFZ-Verteilung {#sec-gfz-methodenanhang} |
| `Berechnungen/sektorenmodell/allokation.ipynb` | 2026-10-29 9e1984e | Quantitative sektorale Allokation {#sec-allokation-notebook} |
| `Berechnungen/thg_budget/03_zielwert_thg_ableitung_2025.ipynb` | 2026-11-30 8fd9a68 | Ergebnisse auf einen Blick |
| `Berechnungen/thg_budget/03_zielwert_thg_intern_forster2026.ipynb` | 2026-11-30 8fd9a68 | Rechenweg |
| `Berechnungen/thg_budget/03_zielwert_thg_intern_senkenvergleich.ipynb` | 2026-11-30 8fd9a68 | THG-Zielwert – interne Szenarien- und Sektorvergleichsrechnung |
| `Kapitel/01-einführung.qmd` | 2026-10-28 3345e56 | Nutzen und Anwendung {#sec-einfuehrung} |
| `Kapitel/02-standard.qmd` | 2026-10-28 3345e56 | Qualitätsstufen und Anforderungen {#sec-standard} |
| `Kapitel/03-allokation.qmd` | 2026-11-30 8fd9a68 | Sektorale Energieallokation {#sec-allokation} |
| `Kapitel/03-gebaeudebestand.qmd` | 2026-11-30 fabec92 | Gebäudebestand und Entwicklungsszenario 2040 {#sec-gebaeudebestand} |
| `Kapitel/03-methodik.qmd` | 2026-10-23 dc46837 | Von nationalen Zielpfaden zur Quartiersbilanz {#sec-methodik} |
| `Kapitel/03-zielszenario.qmd` | 2026-10-29 9e1984e | Nationales Zielszenario 2040 {#sec-zielszenario} |
| `Kapitel/03-zielwert-thg.qmd` | 2026-11-30 fabec92 | Zielwert THG {#sec-zielwert-thg} |
| `Kapitel/04-bilanzregeln.qmd` | 2026-10-23 dc46837 | Systemgrenze des Quartiers {#sec-bilanzregeln} |
| `Kapitel/05-kontext-mobilitaet.qmd` | 2026-10-29 9e1984e | Kontextfaktor Mobilität {#sec-kontext-mobilitaet} |
| `Kapitel/05-kontext-sanierung.qmd` | 2026-10-23 dc46837 | Kontextfaktor Sanierung {#sec-kontext-sanierung} |
| `Kapitel/05-kontextfaktoren.qmd` | 2026-11-30 fabec92 | Kalibrierung der PEQ-Energieanforderungen {#sec-kalibrierung} |
| `Kapitel/07-am-bichl.qmd` | 2026-10-28 3345e56 | Am Bichl III {#sec-am-bichl} |
| `Kapitel/07-anwendung.qmd` | 2026-10-28 3345e56 | Deklaration und Projektphasen {#sec-anwendung} |
| `Kapitel/07-campo-breitenlee.qmd` | 2026-10-28 3345e56 | Campo Breitenlee {#sec-campo-breitenlee} |
| `Kapitel/07-einstieg.qmd` | 2026-10-28 3345e56 | Einstieg und Kontakt {#sec-einstieg} |
| `Kapitel/07-ergebnisse.qmd` | 2026-11-30 fabec92 | Aussagekraft der Ergebnisse {#sec-ergebnisse} |
| `Kapitel/07-praxisbeispiele.qmd` | 2026-10-28 3345e56 | Praxisbeispiele {#sec-praxisbeispiele} |
| `Kapitel/07-renovierungsfahrplan.qmd` | 2026-10-19 4ffb27c | Sanierungsfahrpläne und Entwicklungspfade {#sec-renovierungsfahrplan} |
| `Kapitel/07-ruginnovation.qmd` | 2026-10-30 1bd52fb | RUGInnovation {#sec-ruginnovation} |
| `Kapitel/08-fortschreibung.qmd` | 2026-11-30 fabec92 | Methodenstand und Fortschreibung {#sec-fortschreibung} |
| `Kapitel/09-quickcheck.qmd` | 2026-10-20 ba1e4fb | Generierter Inhalt |
| `Kapitel/_generated/allokation-ergebnisse.qmd` | 2026-10-29 9e1984e | Generierter Inhalt |
| `Kapitel/_generated/gebaeude-abgleich.qmd` | 2026-11-09 5d56e91 | Generierter Inhalt |
| `Kapitel/_generated/gebaeude-endenergie.qmd` | 2026-11-09 5d56e91 | Generierter Inhalt |
| `Kapitel/_generated/gebaeude-pe.qmd` | 2026-11-09 5d56e91 | Generierter Inhalt |
| `Kapitel/_generated/gebaeude-status.qmd` | 2026-10-23 d5507e8 | Generierter Inhalt |
| `Kapitel/_generated/gebaeude-strom.qmd` | 2026-11-09 5d56e91 | Generierter Inhalt |
| `Kapitel/_generated/gebaeude-typologien.qmd` | 2026-10-23 dc46837 | Generierter Inhalt |
| `Kapitel/_generated/transition-stromtabellen.qmd` | 2026-10-23 dc46837 | Generierter Inhalt |
| `Kapitel/anhang-methodenstand.qmd` | 2026-11-30 fabec92 | Annahmen der Zielwertberechnung {#sec-anhang} |
| `Kapitel/anhang-quartiersbilanzierung.qmd` | 2026-10-20 2f26462 | Annahmen der Quartiersbilanzierung {#sec-anhang-quartiersbilanzierung} |
| `Kapitel/anhang-szenariotabellen.qmd` | 2026-10-29 9e1984e | Nationale Energie- und Stromtabellen {#sec-szenariotabellen} |
| `Kapitel/review-gebaeudesektor-2026-11-30.qmd` | lokal neu | Gebäudesektormodell: Datenstand, Änderungen und Aktualisierungsplan {#sec-review-gebaeudesektor-v3} |
| `Kapitel/review-methodik-2026.qmd` | 2026-11-30 fabec92 | Review der Methodik: Verständlichkeit und Gliederung {#sec-review-methodik} |

## Einordnung und Archiventscheidung

- Modellpaket 00–04: behalten, interne Szenarioentwicklung. 02 und 03 zeigen noch Paarungen mit nicht gelieferten Zuständen. 01/04 können Ergebnisse überschreiben und werden nicht automatisch gestartet.
- Neue Ergebnisse liegen vollständig als Snapshots vor; bisheriges JSON-Register enthält Transition_2040_v3 nicht. Die Analyse liest deshalb explizit die beiden gelieferten Ergebnisse, ohne Szenarien neu herzuleiten.
- Analyse: wissenschaftlicher Website-Anhang. Dashboard: nur internes Profil. Allokation und GFZ-Anhang bleiben eigenständige Rechenwege.
- Vier alte Flächenszenarien plus V3-Simulationskennwerte waren ein Zwischenstand und sind kein Ergebnis für Transition_2040_v3.
- Historische Reviews werden hier intern aufbewahrt. Das Archiv vom 05.11. bleibt unverändert. THG-Dateien werden nicht umgebaut.
- Ältere generierte Gebäudetabellen werden aus dem aktiven Kapitel entfernt; aktuelle Tabellen und Grafiken entstehen aus der neuen Analyse.

## Methodische Grenzen

- Ein Freiflächenanteil, der den Saldo angleicht, ist eine bilanzielle Zuordnung, kein Nachweis eines physischen PV-Ausbaus. Bedarf und PV müssen getrennt beurteilt werden.
- Die separate GFZ-Diagnose nutzt weiterhin die vorhandene Geometriezuordnung und GFZ-Verteilung 2021. Sie ist nicht bereits mit den geänderten Herkunftskohorten V3 kalibriert.
- Für Szenarioänderungen dienen RaphaelDs Tabellen und Arbeitsnotebooks. Die veröffentlichte Analyse liest den freigegebenen Export und schreibt ihn nicht zurück.

## Umsetzung

- Analyse liest explizit beide gelieferten CSV-Zustände und prüft NGF/BGF/Strom/PV gegen Kennwerte.csv.
- Dashboard startet mit Transition_2040_v3; Regler für Freiflächen-PV und MIV, Schaltflächen für Saldo-/PV-Angleichung und JSON-Export.
- Kapitel und generierte V3-Grafiken/Tabellen sind an dieselben Exporte angeschlossen. Historische Reviews sind hier abgelegt und aus der Website entfernt.
- Ergebnis: Bedarf 153,3078 PJ/a, PV 146,4933 PJ/a, Saldo −6,8145 PJ/a. Saldoangleichung bei 32,0902 % Freiflächen; PV-Angleichung bei 1,6823 %. Bedarfsabstand +45,3078 PJ/a.
- Die vorherige doppelte V3-Simulationskopie, das Quellenvergleichsnotebook und dessen Exporte sind unter .local/superseded-v3 gesichert, außerhalb der aktiven Datenkette.

## Aktiver Datenfluss

```mermaid
flowchart TD
  R[RaphaelD: Szenarioeditor und Szenariolauf] --> E[results/szenarien: Bestand_2024_v3red und Transition_2040_v3]
  E --> A[Analyse: gelieferte Flächen und Kennwertkontrolle]
  V[scenarios_v3.parquet] --> A
  A --> O[outputs/konsolidierung: Typenflächen und Summen]
  U[UBA-Referenzen und sektorale Allokation] --> D[Internes Dashboard: Freiflächen-PV und MIV]
  O --> D
  A --> Q[Generierte V3-Tabellen und Plotly-Grafiken]
  Q --> B[Hintergrundbericht: Gebäudebestand, Allokation und Kalibrierung]
  D --> J[JSON-Export der gewählten Allokation]
```

## Prüfungen

- Frische Kernel-Ausführung von Analyse und Dashboard erfolgreich; keine Fehlerausgaben in den Codezellen.
- Gelieferte NGF/BGF/Strom/PV-Summen unabhängig rekonstruiert; Differenzen lediglich CSV-Rundung.
- Dashboard geprüft für beide Szenarien, PV-Anteile 0/100 %, Saldo- und PV-Angleichung sowie Unabhängigkeit der Gebäudebilanz vom MIV-Regler.
- Browserprüfung der Schaltflächen und Szenarioauswahl erfolgreich. Heruntergeladener JSON-Export auf Szenario und Quellen-IDs geprüft.
- Vollständiger HTML-Build erfolgreich; zwei alte Querverweise anschließend korrigiert.
- Keine Änderung der THG-Notebooks oder der THG-Kapiteldaten. Kein Push oder Deployment.

## Untervariante Fernwärme, 30.11.2026

Auf Wunsch ergänzt: WP → Fernwärme für MFH_2G/MFH_4G/GWB_5G/GWB_7G, EFH/RH/NiWo unverändert. Typmatching bei gleicher Hülle/PV/Flex/Wetter/Masse; bestehender FW_Wien/FW_erneu-Mix je Geometrie. Keine Optimierungsschleife. Ziel +5/+10 % Strom gegenüber 108 PJ/a nicht erreichbar: vollständiger Wechsel spart 8,5127 PJ/a, verbleiben 144,7951 PJ/a (+34,07 %). Zusätzliche Fernwärme 32,0038 PJ/a. Fläche und PV bleiben erhalten, Strom-/FW-Verlagerung explizit ausgewiesen. Dashboard bleibt auf Originalzuständen.

## Einstellbares Sanierungspaket

Abschnitt 9 der Analyse: zusätzlicher Hüllwechselanteil, Zielklasse Neu_20cm/Neu_30cm, Geometrie- und Versorgungsfilter, WP→FW-Anteil sowie getrennte optionale Nutzerstrom-Effizienzannahme. Prüfung über die vier Eckpunkte der bilinearen Flächenmischung; keine Optimierungsschleife.

Ausweise: gesamte gute Hüllqualität, FW+gut, WP+gut, zusätzlich modernisierte NGF und Zusatzquote pro Jahr (Bestandsfläche 2024, 16 Jahre). Eine gesamte historische/nationale Sanierungsrate ist mangels eindeutiger Neubau-/Sanierungszuordnung der Hüllcodes nicht abgeleitet.

Ergebnis des kombinierten Grenzfalls: 138,9705 PJ/a (+28,68 %). Gute Hüllqualität 79,68 → 95,10 %; zusätzliche Qualitätsumschichtung 457,77 Mio. m² NGF (45,85 % der Zieljahrfläche). Zusatzquote bezogen auf Bestand 2024 über 16 Jahre: 3,215 %/a, keine gesamte tatsächliche Sanierungsrate. Zur bedingten Erreichung von +10/+5 % Strom zusätzlich 23,703/30,049 % Nutzerstromeinsparung erforderlich. Notebook frisch ausgeführt, HTML gebaut; Zusatzannahme nicht technisch validiert.
