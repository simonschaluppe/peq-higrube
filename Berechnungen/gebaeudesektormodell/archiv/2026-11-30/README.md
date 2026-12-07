# Gebäudesektormodell: V3-Szenarien und Kalibrierung

Aktive Szenarien: `Bestand_2024_v3red` und `Transition_2040_v3`, Lieferung RaphaelD, Commit `37c1ed0` vom 30.11.2026.

## Wissenschaftliche Analyse

`Gebaeudesektormodell_Analyse.ipynb` liest explizit die gelieferten `results/szenarien/<ID>/Verteilung.csv`, `Kennwerte.csv` und `laufprotokoll.json`. Es verbindet die Flächen mit der in `config/projekt.json` ausgewählten Simulation `scenarios_v3.parquet`. Die Originale werden nicht überschrieben. Flächen- und Energiekontrollen, Aggregation, Top-down-Abgleich und Freiflächenanteile stehen direkt im Notebook. Das bisherige JSON-Szenarioregister wird für diesen Exportvergleich nicht verwendet.

Die Szenarioentwicklung bleibt Aufgabe des konsolidierten Modellpakets und seiner Notebooks 01/04. Dort existieren JSON- und Excel-Steuerungen; nicht alle ursprünglichen Eingabepfade sind im Checkout vorhanden. Die Ergebnis-Snapshots enthalten die verwendeten Eingaben. Keine automatische Prior-Ableitung oder Flussoptimierung beim Rendern der Website.

## Ausführen

Aus dem Repository:

```bash
python Berechnungen/gebaeudesektormodell/execute_notebook.py
python Berechnungen/gebaeudesektormodell/execute_notebook.py --dashboard
```

Benötigt: numpy, pandas, pyarrow, matplotlib, plotly, openpyxl, nbformat, nbclient und ein Python-Jupyter-Kernel.

## Aktive Ausgaben

- `outputs/konsolidierung/`: Typenflächen, Summen, Kennwertkontrolle, Quellen-Hashes, Top-down-Abgleich und Geometriebeiträge.
- `outputs/dashboard/`: Dashboard-HTML und JSON mit exakt den beiden gelieferten Szenarien.
- `Kapitel/_generated/gebaeude-v3-*.qmd` und `Abbildungen/methodik/gebaeude_v3_*.html`: direkt von der Analyse erzeugte Berichtsinhalte.

Andere ältere Dateien unter `outputs/` sind nicht die aktuelle Datenquelle. Die historische Dichte-Zielersetzung wird nicht ausgeführt. Die separate GFZ-Diagnose verwendet die bisherige Zuordnung von Geometrien zur GFZ-Verteilung 2021; eine Anpassung an V3-Herkunftskohorten ist fachlich offen.

## Dashboard

Start ist `Transition_2040_v3`. Der Freiflächen-PV-Regler verschiebt den nationalen PV-Anteil zwischen Gebäuden und zentralem System. Zwei Schaltflächen unterscheiden Saldoangleichung und Übereinstimmung der Gebäude-PV. Nicht umsetzbare Anteile außerhalb 0–100 % werden ausgewiesen und nicht automatisch gekappt. Der MIV-Regler verändert nicht die reine Gebäude-Strombilanz. Einstellungen und Datenherkunft lassen sich als JSON sichern. Das Dashboard ist ausschließlich im internen Quarto-Profil eingebunden.

Interne Bestandsaufnahme und Ablauf: `docs/intern/gebaeudesektor/Arbeitsplan_2026-11-30.md`. Historische Reviews sind nicht mehr Teil der Website-Navigation.

## Untervarianten Fernwärme und Sanierung

Abschnitt 8 der Analyse prüft zusätzliche Fernwärme statt WP in MFH_2G, MFH_4G, GWB_5G und GWB_7G. Abschnitt 9 enthält editierbare Eingaben `SANIERUNGSANTEIL`, `ZIEL_HUELLE`, `SANIERUNGS_GEOMETRIEN`, `SANIERUNGS_VERSORGUNGEN`, `FW_WECHSELANTEIL` und die separat gekennzeichnete Zusatzannahme `NUTZERSTROM_EINSPARUNG` (Standard 0). Beide Varianten verändern weder RaphaelDs Eingänge noch die Ausgangsszenarien des Dashboards.

Die Rechnung prüft vier Eckfälle und zeigt den zusätzlichen Flächenumfang, gute Hüllqualität insgesamt und die Schnittmengen FW/WP mit guter Hülle. Die Jahresquote beschreibt nur die zusätzliche modellierte Umschichtung, keine aus den Hüllcodes abgeleitete gesamte Sanierungsrate. Ergebnisse und Parameter stehen unter `outputs/konsolidierung/fernwaerme_variante/` und `outputs/konsolidierung/sanierung_variante/`. Bedingte Zielkonfigurationen mit Nutzerstromreduktion sind als zusätzliche Annahmen ausgewiesen, nicht als technisch validierte Effizienzpotenziale.

## Grafischer Maßnahmenvergleich

Abschnitt 10 stellt RaphaelD, reine Suffizienz, sektorweite maximale Hüllverbesserung, Hülle+FW, Biomasse in EFH, technische Kombination und Kombination mit Rest-Suffizienz gegenüber. Anders als Abschnitt 9 umfasst die maximale Hüllverbesserung hier alle Versorgungsgruppen. Einfamilienhaus-Biomasse ersetzt ausschließlich WP-Flächen in EFH_1G/EFH_2G. Originalfläche und sonstige Schlüsselmerkmale bleiben erhalten.

Die Kombinationsanteile und Zieltoleranz sind in der Eingabezelle editierbar. Der Default ist ein technischer Grenzfall, keine Umsetzungsempfehlung. Neben Stromlücke und Suffizienzbedarf zeigen die Diagramme Stromanwendungen, Endenergieträger, Hüllqualität und zusätzliche Flächenmaßnahmen. Reine Suffizienz zielt standardmäßig auf exakte Übereinstimmung; die Kombination mit Rest-Suffizienz auf +10 %. Zieltabellen enthalten zusätzlich 0/5/10 %. CSV, Parameter-JSON und eigenständige Plotly-HTML liegen in `outputs/konsolidierung/massnahmenvergleich/`. Farben sind zentral in `styles/plotly_formatting.py` definiert.


### Interaktive Maßnahmen im Dashboard

Das Dashboard berechnet acht flächengewichtete Eckfälle je Szenario und Zielhülle direkt im Notebook. Regler: ursprüngliche WP-Fläche zu FW (MFH/GWB) oder Biomasse (EFH), zusätzliche Hüllverbesserung 0–100 %, Zielhülle Neu_20/30cm, Nutzerstrom/Beleuchtung 50–150 %, PV-Flächenfaktor 0–200 %. Ausgangswerte: keine Umschichtung, Faktoren 100 %. Die jährliche Zusatzquote bezieht sich auf Bestands-NGF 2024 und 16 Jahre; sie ist keine historische Gesamtsanierungsrate. GFZ-/PE-Diagnose bleibt auf dem gelieferten Ausgangszustand. JSON-Export Schema 2 enthält Parameter, Regeln und Ergebnisse. Die maximale Kombination wird gegen das Analyse-Notebook kontrolliert.
