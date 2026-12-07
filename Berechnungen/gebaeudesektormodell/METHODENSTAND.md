# Methodenstand vom 07.12.2026

## Welche Version gilt?

| Ebene | Aktiver Stand | Herkunft |
|---|---|---|
| Simulation | [scenarios_v4.parquet](Gebaeudesektor_konsolidiert/data/simulation/scenarios_v4.parquet), 43.200 Typen | Raphael, 97f9cef vom 02.12. |
| Gewichtung 2024 | [Bestand_2024_v4_2red](Gebaeudesektor_konsolidiert/results/szenarien/Bestand_2024_v4_2red/) | 9bd1c18 vom 04.12. |
| Gewichtung 2040 | [Transition_2040_v4_2_HighDH](Gebaeudesektor_konsolidiert/results/szenarien/Transition_2040_v4_2_HighDH/) | 9bd1c18 vom 04.12. |
| National | [Mastertabellen](../../Daten/sektorenmodell/), WEM/WAM 2023 und 2025, Transition 2023 für 2040 | [Fundstellen](outputs/konsolidierung/fundstellen.csv) |
| Allokation | [Referenzfall](../sektorenmodell/outputs/allokation/referenzfall.csv) | allokation.ipynb, 80 % MIV, 0 % Freiflächen, 5 PJ Nettoexport im Modell, 7 PJ in der Quelle |
| Dichte | [Bestandsdaten 2021](../gfz_at/outputs/recalculated/gfz_distribution_by_province_use_storeys.csv) | gfz_zuordnung.xlsx, bestehende Zuordnung je Geometrie |

V4 bezeichnet die Typensimulation, V4.2 die Gewichtung. Die Paketfassung 1.6.3-AP6 ist eine separate Versionsachse. Pro Zustand enthalten Verteilung.csv die Flächen, Kennwerte.csv den Kontrollwert und laufprotokoll.json die Zustands-ID. Die Eingaben des damaligen Laufs stehen unter eingaben/. Das [Manifest](outputs/konsolidierung/quellen.csv) erfasst die aktuell vorliegenden Dateien. Das alte Protokoll belegt die Parquet-Datei nur schwach über Pfad, Größe und Zeitstempel. Der aktuelle SHA-256 lässt sich nicht rückwirkend bestätigen.

## Zusatzlieferung und offene Vergleiche

- [Modellbeschreibung](Gebaeudesektor_konsolidiert/docs/Modell_Gebäudesektor.docx) und [Gebäudepool](Gebaeudesektor_konsolidiert/data/referenz/gebaeudepool.xlsm) dokumentieren Annahmen und Presets. Keine Makros ausgeführt.
- [Daten zum Gebäudesektor](Gebaeudesektor_konsolidiert/data/referenz/Daten%20Gebaeudesektor%20AT.xlsx), Blatt UBA_Transition, D7 enthält 108 PJ Strom. D8 nennt 129 PJ Wärme. [UBA REP-0880](https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0880.pdf#page=63), Tabelle 17, nennt 78 PJ Fernwärme für Gebäude. Die genaue Zusammensetzung von D8 ist zu klären. Als Fernwärmereferenz ergeben 78 PJ eine Abweichung von +4,78 TWh. Ein Vergleich mit D8 ergäbe −9,38 TWh. D5 enthält 63 PJ Biomasse inklusive Biomethan. Vor einer Bewertung ist die Trägerabgrenzung zu prüfen.
- Die Statistik für 2024 ist separat mit Bedarf, Verbrauch, Wetter und Sektorgrenzen zu harmonisieren. Die Kontrollsummen bestätigen die Reproduktion der Lieferung. Die angekündigte alternative NiWo-Rechnung ist kein aktiver Zustand. Die 27,37 % sind eine bedingte Reduktion des Nutzerstroms bei fixem technischem Bedarf. Eine Suffizienzannahme des UBA ist damit nicht nachgewiesen.

## Interpretation und Grenzen

Der Ersatz des Gebäudestroms ändert den publizierten Bedarf von 125 auf 132,98 TWh/a. Eine vollständige Neuberechnung der übrigen Sektoren findet nicht statt. Die nationale Vergleichstabelle bleibt von der darunter angezeigten Transition-Allokation getrennt. Die grafische Deckungsrechnung begrenzt Gebäude-PV auf das zugeordnete Budget, um die Freiflächen-PV nicht doppelt zu zählen. Die ungekürzte physische Erzeugung steht im Gebäudevergleich. Der Quellenrest −2 PJ und der Modellrest 0 PJ sind im Referenzfall getrennt.

Die Zuordnung über PEI_balance liefert 35,24 % der NGF 2040. Unter der alternativen GFZ-Gewichtung 2021 ergeben sich 25,33 %. Die Abweichung zeigt die Sensitivität zur Dichtezuordnung. Das sind Typenflächen. Räumliche Quartiere und eine eigenständige PEQ+M-Klassifikation sind offen. Die Deckungsquote kann 100 % überschreiten, weil der gesamte positive Gruppensaldo ins Verhältnis zu den negativen Einzelsalden außerhalb der Gruppe gesetzt wird.

[Flächenmodell](Gebaeudesektor_konsolidiert/notebooks/03_Flaechenstroeme.ipynb) und [Regeln](Gebaeudesektor_konsolidiert/config/flaechenstroeme/) liefern einen zulässigen Übergang. Alle zehn Maßnahmenkontrollen bestanden. Die 1,43 % thermische Sanierungsrate und 2,36 % Versorgungswechselrate beziehen sich auf die NGF von 2024 pro Jahr, gemittelt über 16 Jahre.

## Technisches Prüfprotokoll

Am 07.12. blockierte der reguläre nbclient-Start unter Windows beim lokalen Socketpaar in asyncio vor der ersten Zelle. Die unveränderten Rechenzellen beider Notebooks wurden direkt im IPython-Prozess in Reihenfolge ausgeführt und mit Ausgaben gespeichert. Beim Beenden meldete IPython eine schreibgeschützte History-Datenbank. Die Ergebnisse waren bereits geschrieben. Das Ergebnismanifest wird erst in der letzten Analysezelle vervollständigt. Ein während der Berechnung gestarteter Viewer meldete den fehlenden manifest_sha256 und wurde nach Abschluss erfolgreich neu ausgeführt.

Die reguläre Ausführung mit Jupyter-Kernel bleibt ungeprüft. Quarto verwendet gespeicherte Ausgaben. Die GFZ-Berechnung liegt seit der Konsolidierung in Abschnitt 11 der Analyse. Die aktualisierten Zellen wurden mit dem vorhandenen Typenexport in IPython ausgeführt. Keine Veröffentlichung. Archiv und Wiederanlauf siehe [README](README.md).


Quarto 1.10.19 hat die Profile intern und publikation am 07.12.2026 mit gespeicherten Ausgaben gerendert. Die Ergebnisübersicht liegt unter Kapitel/forschungsstand.qmd. In 02 und 03 bleiben die historischen Register in Jupyter verfügbar. Im Buch erscheinen die Auswertungen des aktiven Paars.
