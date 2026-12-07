# Ergänzung 03.12.2026 – Endenergie nach Nutzung und Deckung des Strombedarfs

Grundlage: lokaler Projektstand vom 03.12.2026 (Dateien vor der Änderung mit SHA-256 abgeglichen). Fassung `1.6.3-AP6` unverändert.

## Umfang

| Aufgabe | Umsetzung |
|---|---|
| Spalten in `WANTED` | `nutzungsspalten()` aus den Zuordnungskonstanten `STROM_NUTZUNG`, `THERMISCH_NUTZUNG`, `UMWELT_NUTZUNG`, `STROMQUELLEN` |
| Schritt `_energie_nutzung` | nach `_energie_bilanzen` in `analysiere_zustand`; liefert `Endenergie_Nutzung`, `Stromdeckung`, `Nutzung_Kontrolle` |
| Fehlende Spalten | NaN (Status `Kennwerte unvollständig` → `UNVOLLSTAENDIG`), nie 0 |
| Nicht existente Kombinationen | werden nicht erzeugt (z. B. Fernwärme × Kühlen, PV Überdeckung × Nutzerstrom/Lüftung) |
| Kontrollen (a)–(c) | nicht sperrend; Status `OK`/`ABWEICHUNG`/`NICHT_PRUEFBAR`, Toleranz max(0,01 GWh/a; 10⁻⁶ relativ); Warnung bei nicht OK |
| Kennwerttabelle | Gruppen `Energie: Endenergie nach Nutzung` und `Energie: Stromdeckung nach Nutzung`, GWh/a |
| Export | Blätter `Endenergie_Nutzung`, `Stromdeckung`, `Nutzung_Kontrolle` in `Szenario.xlsx` |
| Grafiken | `grafik_endenergie_nutzung(erg, traeger='Strom')`, `grafik_stromdeckung(erg, szenario=None)`; in `grafiken(erg)`; None ohne Daten; Umgebungswärme ausgeschlossen |
| Notebook 02 | je ein Markdown- und Codeabschnitt; zusätzlich fehlender Erläuterungsblock vor `grafik_effizienz_beitrag` ergänzt |
| Randbedingungen | bestehende Gruppen, Schlüssel und `sv.vergleiche` unverändert. `grafik_energie` blendet die zwei neuen Detailgruppen aus, damit die Grafik wie bisher bleibt |

## Prüfung mit realen Daten (Prüfumgebung, `scenarios.parquet`)

- Zeilenweise über alle 43 200 Typen: (a) `EUI_plugAuxLight + EUIh_el + EUIc_el + EUIdhw_el + EUIv_el − (EUI_el_total − EUIev_el)` max. 0,0000 kWh/m²; (b) Summe der Quellen je Nutzung − Bedarf max. 0,0000; (c) Fernwärme, Erdgas, Biomasse, other max. 0,0000.
- `EUIh_el` enthält `EUIh_el_aux` (Kessel-/Fernwärmetypen: `EUIh_el` = `EUIh_el_aux` = 3,38 kWh/m²). `EUI_auxiliary` enthält sie nicht. Daher keine Doppelzählung.
- `EUIdhwdirect_el` = 0 in allen Typen; `PV_to_Edhw` = `PV_to_Edhw_direct`.
- Bestand_2024 mit Energieanalyse: 30 von 30 Kontrollen `OK`. Summe über die Nutzungen (Haushalte) 118 110 GWh/a = bisherige `SUMME ohne Umgebungswärme` 118 110 GWh/a. Laufzeit der Analyse ca. 3 s.
- Vergleich Bestand_2024 / Transition_2040: 153 neue Kennwerte `VERGLEICHBAR`; Export mit beiden Grafiken erfolgreich; Grafiken visuell geprüft.
- Nicht geprüft: `scenarios_v3.parquet`, `scenarios_v4.parquet` (nur lokal vorhanden). Die Kontrollen in `Nutzung_Kontrolle` zeigen dort jede Abweichung.

## Testlauf (Prüfumgebung, Python 3.14, pandas 3.1)

- Neu `tests/test_energie_nutzung.py`: 11 Tests, alle OK.
- Gesamtsuite vor der Änderung (lokaler Stand): 104 Tests, 9 Fehlschläge, 6 Fehler.
- Gesamtsuite nach der Änderung: 115 Tests, 5 Fehlschläge, 6 Fehler. Alle verbleibenden Fälle bestanden schon vorher und sind von der Änderung unabhängig:
  - `test_notebook_sicherheit.test_standardwerte`: Schalter in 01/03/04 lokal auf `True` (Arbeitsstand).
  - `test_vergleich.test_status_paar`: Test erwartet `NICHT_VERGLEICHBAR` bei abweichender Energiebasis; lokal auf `BEDINGT_VERGLEICHBAR` geändert. Der Test ist anzupassen.
  - `test_massnahmen` (2): Definition meldet `HINWEIS` statt `OK`.
  - `test_szenario.test_projektpfade_relativ` sowie 6 Fehler (Notebook-Läufe, `test_prioren`, `Wachstumspaar`, `drittes_szenario_wachstum`): Eingabe- und Ergebnisdateien, die nur lokal liegen (`abgeleitet/…Wachstum.xlsx`, `scenarios_v4.parquet`, registrierte Ergebnisse).
  - Durch die Ergänzung behoben: `test_abschnittstexte_vollstaendig` und `test_keine_verbotenen_muster_und_markdown` (Erläuterungsblock vor der Effizienz-Grafik).

## Änderungsnachweis (SHA-256, erste 12 Zeichen)

| Datei | vorher (lokal) | nachher |
|---|---|---|
| `modell/gebaeudesektor.py` | 9f5739d6482c | 52d50525b6e3 |
| `modell/szenarienvergleich.py` | 020f6ab8f595 | 6657a1c604be |
| `notebooks/02_Szenarienvergleich.ipynb` | a86c4150062f | 5a6f11f2a3f7 |
| `tests/test_energie_nutzung.py` | – | c619e1bde4da |
| `CHANGELOG.md` | e739c18b8471 | 175bfd67482c |
| `docs/BEDIENUNG.md` | d9f6d8656353 | e544bb66e2e2 |
| `docs/DATENSCHEMATA.md` | fc7d31609b81 | 962cc96ca349 |
| `docs/OFFENE_PUNKTE.md` | ba00ef871b3c | 0459638da2ec |

Notebook 02: Zellinhalte und Ausgaben der bestehenden Zellen sowie die lokalen Werte (`VERGLEICH`, `SZENARIEN`) unverändert; nur vier neue Zellen und ein Markdown-Block eingefügt.

## Wirkung und offene Punkte

- Zustands-ID: `gebaeudesektor.py` geht mit SHA-256 in die ID ein. Bei der nächsten Berechnung erhalten alle Szenarien neue IDs; `04_Szenariolauf` erkennt sie als neu zu rechnen. Gespeicherte Ergebnisse bleiben lesbar. Flüsse und Vergleiche sind nach der Neuberechnung neu zu erzeugen.
- Hilfsenergie, Warmwasser `EUIdhwdirect_el` und `PV_to_Edhw`: siehe `docs/OFFENE_PUNKTE.md`.
- Lokal: Szenarien mit Energieanalyse neu rechnen, in 02 die beiden Grafiken prüfen und `Nutzung_Kontrolle` für die v4-Basis ansehen.
