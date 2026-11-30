> HISTORISCHER ZWISCHENSTAND: V3-Simulation mit alten Flächenszenarien, vor RaphaelDs Lieferung. Nicht für aktuelle Aussagen oder Veröffentlichung verwenden. Maßgeblich ist Arbeitsplan_2026-11-30.md und die aktuelle Analyse.

# Gebäudesektormodell: Datenstand, Änderungen und Aktualisierungsplan {#sec-review-gebaeudesektor-v3}

Stand **30. November 2026** · interne Bestandsaufnahme auf `main`. Dieser Bericht trennt den aktuellen Rechenstand von noch nicht nachgeführten Berichtskapiteln. Die Prüfung basiert auf den lokal vorhandenen Git-Historien beider Repositories; es wurde kein Remote-Update vorausgesetzt.

## Aktuelles Ergebnis

Die neue Quelle ist **PEExcel / Building Sector V3**, `data/building_typologies/building_sector_v3/scenarios_harmonisiert.parquet`, eingeführt mit [e7c445a vom 24.11.2026](https://github.com/simonschaluppe/peexcel/commit/e7c445a). Sie enthält **43.200 Typen und 1.213 Spalten**. Nach Entfernung von Leerzeichen an den Schlüsselbestandteilen stimmen sämtliche Typenschlüssel mit der bisher verwendeten Simulation überein. Neue Kennwerte bedeuten hier keine Erweiterung des Typenkatalogs.

Alle positiv gewichteten Typen der vier vorhandenen Flächenszenarien sind abgedeckt. Die Verteilungen wurden unverändert übernommen; die Quelle wurde als eigene Datei versionierbar in das Modellpaket kopiert. Der alte Simulationsstand bleibt für den Quellenvergleich erhalten.

**Strombilanz ohne Mobilität; Energieangaben in PJ/a:**

| Szenario | NGF [Mio. m²] | Bedarf | PV | Saldo | Abstand zu +41 |
|---|---:|---:|---:|---:|---:|
| Bestand 2024 | 889,87 | 137,28 | 33,24 | -104,05 | -145,05 |
| Transition 2040 | 889,87 | 144,94 | 106,84 | -38,11 | -79,11 |
| Transition 2040 Wachstum | 950,00 | 158,36 | 114,05 | -44,31 | -85,31 |
| Transition 2040 ambitioniert | 950,00 | 146,51 | 139,40 | -7,11 | -48,11 |

Top-down: 108 PJ/a Gebäudestrombedarf und 149 PJ/a nationale PV. Bei Zuordnung der gesamten PV zum Gebäudesektor resultieren **+41 PJ/a**. Dieser Gebäudeanteil ist ein veränderbarer Allokationsparameter. Bei einem Anteil α lautet der zugeordnete Zielsaldo **149 × α − 108 PJ/a**. Ein negativer Abstand in der Tabelle bedeutet Unterschreitung des zugeordneten Saldos. Bestand 2024 dient dem zeitlichen Vergleich und ist kein 2040-Zielszenario.

Das ambitionierte Szenario hat gegenüber diesem Ziel sowohl zu wenig PV als auch einen höheren Strombedarf. Der Quellenwechsel allein erklärt nur einen kleinen Teil des Abstands: Beim ambitionierten Szenario sinkt der Saldo gegenüber der vorherigen Simulation um rund **1,73 PJ/a**, während die PV-Erzeugung praktisch gleich bleibt. Die entscheidende offene Frage ist damit die Kombination aus Flächenmix, energetischen Typenkennwerten und nationaler PV-Allokation.

Reproduzierbare Tabellen, Quellen-Hashes und unabhängige Summenkontrollen stehen im [V3-Prüfnotebook](../Berechnungen/gebaeudesektormodell/V3_Quellenabgleich.ipynb). Die [Modellanalyse](../Berechnungen/gebaeudesektormodell/Gebaeudesektormodell_Analyse.ipynb) und das [interne Dashboard](../Berechnungen/gebaeudesektormodell/Internes_Kalibrierungsdashboard.ipynb) verwenden jetzt V3.

## Was hat sich wann geändert?

Die Datumsangaben bezeichnen Git-Commits, nicht das Simulationsdatum jedes einzelnen Typs.

| Datum | Repository / Commit | Änderung und Bedeutung |
|---|---|---|
| 23.–24.10.2026 | peq-higrube, `d5507e8`, `cf8a181` | Excel-Modell mit 900 Archetypen; interaktives Dashboard, Typenauswahl und virtuelle Zielersetzung. Historischer Ansatz. |
| 25.–26.10.2026 | peexcel, `7fd741f`, `3219e53` | Batch-Simulationen und Ausbau der Gebäudetypologien. |
| 29.10.2026 | peq-higrube, `9e1984e` | Nationale Gebäude-/MIV-Allokation und Budgetabschluss überarbeitet. |
| 04.–06.11.2026 | peexcel, `d2a13b7`, `22b49db` | V2 zunächst mit 32.400 Varianten; anschließend inklusive PV0 mit 43.200 Varianten. |
| 09.11.2026 | peq-higrube, `5d56e91` | Refactoring des Gebäudesektormodells, alte Notebooks archiviert, Umstieg auf Parquet; Warnhinweise in Kapiteln. |
| 18.11.2026 | peq-higrube, `270f845` | Konsolidiertes Modellpaket mit Statistik, aufgelösten Verteilungen und vier Flächenszenarien übernommen. |
| 20.11.2026 | peq-higrube, `e22cfc0`, `fbedef7` | Analyse und Website angebunden; Dashboard anschließend vereinfacht. Alte Auswahl-/Zielersetzungslogik nicht mehr aktiv. |
| 24.11.2026 | peexcel, `e7c445a` | `building_sector_v3/scenarios_harmonisiert.parquet` und Heizwärmebedarfsvergleich mit EAW-Defaults hinzugefügt. |
| 24.11.2026 | peexcel, `57c371c` | Separate Geometrieanalyse (`building_sector_geo`); nicht mit V3 vermischt. |
| 25.11.2026 | peexcel, `95b7dac` | Notebook zur Angleichung der Szenarionamen an die Verteilungsdateien. |
| 30.11.2026 | peq-higrube, lokaler Arbeitsstand | V3 importiert, vier Szenarien neu gerechnet, Quellenvergleich und dieser Aktualisierungsplan ergänzt. |

Das veröffentlichte Dashboard war bei der Prüfung am 30.11.2026 unter seiner bisherigen URL erreichbar (HTTP 200). Auch das Analyse-Notebook ist online vorhanden. Es fehlt damit nicht die Seite selbst: Die Funktionalität und Datengrundlage haben sich gegenüber Oktober geändert. Die neuen V3-Ergebnisse dieses Arbeitsstands sind lokal; sie wurden noch nicht veröffentlicht.

## Datenfluss bis zum Hintergrundbericht

```{mermaid}
flowchart TD
  P["PEExcel: 43.200 Typensimulationen<br/>Building Sector V3, 24.11.2026"] --> I["Unveränderte Kopie + SHA256<br/>data/simulation/building_sector_v3"]
  S["Statistik Austria 2024<br/>Typologiekatalog"] --> F["Konsolidiertes Gebäudesektormodell<br/>vier aufgelöste Szenarioverteilungen"]
  A["Annahmen: Fläche, Hülle, Versorgung,<br/>PV, Flexibilität, Wetter, Masse"] --> F
  F --> W["Modellanalyse: nationale NGF je Typ"]
  I --> J["Verknüpfung über normalisierten Typenschlüssel<br/>NGF × spezifische Simulationskennwerte"]
  W --> J
  J --> O["outputs/konsolidierung<br/>Typenflächen, Strom-/PE-Summen, Herkunft"]
  U["UBA Transition 2040<br/>normierte Bedarf-/Erzeugungstabellen"] --> T["allokation.ipynb<br/>PV Gebäude/Freifläche, MIV-Anteil"]
  O --> D["Internes Dashboard<br/>Szenarioauswahl und Bottom-up-/Top-down-Abgleich"]
  T --> D
  G["GFZ-Verteilung 2021 + Geometriezuordnung<br/>Dichteparameter aus V3"] --> V["Separate PE-Zielbewertung<br/>keine Änderung physischer Stromflüsse"]
  O --> V
  V --> D
  O --> R["Quarto-Hintergrundbericht<br/>Gebäudebestand, Allokation, Kontextfaktoren, Ergebnisse"]
  T --> R
  D --> N["Interner Anhang; nicht Publikationsprofil"]
  R --> H["Quarto HTML → Veröffentlichung nach Freigabe"]
```

**Die wesentlichen Transformationen:** Der Rechenkern erzeugt aus Statistik und aufgelösten Verteilungen nationale Typenflächen. Das Analyse-Notebook multipliziert diese NGF mit den spezifischen Simulationsergebnissen. Die PV-Erzeugung kommt aus `PV_total`, der Betriebsstrom aus `EUI_el_total − EUIev_el`. Die nationale Allokation wird getrennt gerechnet. Eine virtuelle Dichtebewertung beschreibt Zielabstände; sie ersetzt in diesem Modellstand keine realen Energieflüsse.

## Welche Dateien und Seiten sind zu aktualisieren?

Die Statusliste unterscheidet neu berechnete Inhalte, redaktionelle Altstände und unabhängige Quellen. Sie ist zugleich die Arbeitsliste für die anschließende Überarbeitung.

| Inhalt / Einstieg | Status am 30.11.2026 | Nächster Schritt |
|---|---|---|
| `Gebaeudesektormodell_Analyse.ipynb` | **Aktualisiert auf V3** | Zentrale nachvollziehbare nationale Aggregation; vier Szenarien neu ausgeführt. |
| `Internes_Kalibrierungsdashboard.ipynb` und `dashboard_density.js` | **Aktualisiert auf V3** | Szenario- und Allokationsregler nutzbar; eigener Gebäudevergleich ohne MIV. Historische Typenfilter nicht reaktiviert. |
| `V3_Quellenabgleich.ipynb` | **Neu** | Abdeckung, Kennwertänderung und Top-down-Abstand gemeinsam prüfen. |
| `Gebaeudesektor_konsolidiert/notebooks/00_Start.ipynb` | **Eingangsprüfung** | Liest Projektkonfiguration; kein eigenständiger Ergebnisbericht. |
| `…/notebooks/01_Szenario.ipynb` | **Fachlicher Szenarioeditor** | Bei Änderungen der Flächenannahmen einsetzen; aktivierte Prior-Ableitung und Ersetzen-Schalter vor Ausführung prüfen. Für V3-Import nicht ausgeführt. |
| `…/notebooks/02_Szenarienvergleich.ipynb`, `03_Flaechenstroeme.ipynb` | **Gesondert auszuführen** | Erwarten exportierte Modellzustände bzw. Flächenströme; nicht mit aktuellen Analyseexporten gleichsetzen. |
| [Gebäudebestand](03-gebaeudebestand.qmd) | **Überarbeiten – hoher Bedarf** | Alte 900-/32.400-Varianten-Auswertung, Testflächen und Altgrafiken durch konsolidierten 43.200-Typen-Stand ersetzen. Aktuelle Ergebnistabelle vorangestellt. |
| [Allokation](03-allokation.qmd) | **Teilweise überarbeiten** | Top-down-Quellen bleiben; typologischen Gegenvergleich und historische PEQ-Annahmen auf V3 beziehen. |
| [Kontextfaktor Dichte](05-kontextfaktoren.qmd) | **Überarbeiten – methodisch** | Historische EE-Zielersetzung von aktueller separater PE-Zielbewertung abgrenzen; keine automatisch erzeugte physische Deckung ausweisen. |
| [Ergebnisse](07-ergebnisse.qmd) | **Überarbeiten** | Alte Bilanzvergleiche und Typenabbildungen ersetzen; V3-Quelle und Flächenszenario angeben. |
| [Fortschreibung](08-fortschreibung.qmd), [Methodenstand](anhang-methodenstand.qmd) | **Querverweise nachführen** | Modell-/Quellenstatus und offene Kalibrierung konsistent nachtragen. Bestehende laufende THG-Redaktion in diesen Dateien nicht verändert. |
| [Review Methodik](review-methodik-2026.qmd) | **Historisches Redaktionsprotokoll** | Oktoberzahlen nicht als aktuelle Ergebnisse verwenden; Verweis auf diesen Datenstand ergänzt. |
| `Kapitel/_generated/gebaeude-*.qmd`, `Abbildungen/methodik/typen_deckung.html`, `sektorvergleich.html` | **Altstände ersetzen** | Nicht an V3 angeschlossen; nur mit explizit passender Aggregation neu erzeugen. |
| `outputs/konsolidierung/`, `outputs/dashboard/`, `outputs/audit_v3/` | **Aktuelle Exporte** | Diese Pfade für den neuen Rechenstand verwenden. |
| ältere Dateien direkt unter `outputs/`, `dashboard_template.html`, `archiv/` | **Historisch / nicht aktiver Dashboard-Pfad** | Nicht mit den konsolidierten Ergebnissen vermischen. |
| `Berechnungen/sektorenmodell/allokation.ipynb` | **Unabhängiger Top-down-Rechenweg** | Kein V3-Import nötig; Allokationsparameter beim Vergleich angleichen. |
| [Sektorales Zielbild](03-zielszenario.qmd), [UBA-Tabellenanhang](anhang-szenariotabellen.qmd), GFZ-Analyse | **Quelle unverändert** | Keine Neuberechnung allein wegen V3; Links und Bezugsjahre beibehalten bzw. prüfen. |
| Zielwert THG und Sanierungs-/Mobilitätskontext | **Kein pauschaler V3-Austausch** | Separate Datenketten; nur übernommene Gebäudeflächen/-energiesummen im weiteren Review nachführen. |

## Offene fachliche Entscheidungen

1. **Flächenszenario:** Welcher der drei 2040-Flächenmixe ist die gemeinsame Referenz? Konstante NGF und Wachstum auf 950 Mio. m² liefern unterschiedliche Aggregationen.
2. **PV-Allokation:** Welcher Anteil der 149 PJ wird dem Gebäudesektor zugerechnet? Der Startwert 100 % dient dem bisherigen Vergleich und ist im Dashboard veränderbar.
3. **Simulationen:** Die Lieferung heißt harmonisiert und ist mit einem Heizwärmebedarfsvergleich dokumentiert. Welche fachlichen Eingaben je Typ gegenüber V2 geändert wurden, benötigt ergänzend ein Simulations-/Änderungsprotokoll aus PEExcel; der Commit allein belegt keine vollständige Ursachenanalyse.
4. **GFZ und Zielbewertung:** Die vorhandene GFZ-Verteilung von 2021 wird für die Szenarioflächen verwendet. Die Kurve kommt aus den V3-Parametern (`cfd_fPE=1,63`, `A=38`, `dx=0,15`, `EUI=33`, Begrenzung 125). Die Übertragbarkeit auf 2040 sowie die Abgrenzung zu älteren EE-Dichtekurven bleiben fachlich zu entscheiden.
5. **Systemgrenze:** Der aktuelle Vergleich beantwortet die Stromfrage. Eine vollständige Endenergiebilanz einschließlich nicht-elektrischer Wärme ist damit noch nicht nachgewiesen.

## Reproduktion und Veröffentlichung

Aus dem Repository nacheinander ausführen:

```bash
python Berechnungen/gebaeudesektormodell/execute_notebook.py
python Berechnungen/gebaeudesektormodell/execute_notebook.py --audit
python Berechnungen/gebaeudesektormodell/execute_notebook.py --dashboard
```

Die neue Simulation liegt unter `Gebaeudesektor_konsolidiert/data/simulation/building_sector_v3/`; `herkunft.json` nennt Originalpfad, Commit und SHA256. `config/projekt.json` wählt diese Datei. Der Prüfanhang enthält die wissenschaftlichen Vergleichsrechnungen direkt in ausführbaren Zellen. Es wurde keine Optimierungs- oder Neukalibrierungsschleife durchgeführt.
