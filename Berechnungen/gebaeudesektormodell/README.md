# Gebäudesektor Österreich | Arbeitsstand 07.12.2026

**Für die Besprechung** zuerst [Dashboard öffnen](outputs/dashboard/index.html). Die lokale HTML-Datei funktioniert ohne Server. Oben stehen die nationalen Referenzen, darunter die beiden fixierten Zustände. MIV und Freiflächen verändern die Allokation. Die Typenfilter weiter unten wirken ausschließlich auf die Detailauswahl.

**Für die wissenschaftliche Prüfung** [Analyse-Notebook](Gebaeudesektormodell_Analyse.ipynb) öffnen. Abschnitte 1–4 behandeln Flächen, Energie und Kontrollsummen, 5–7 die Zielwerte und PV-Allokation, 8–9 den nationalen Vergleich und den Nutzerstrom, 10 die Flächenflüsse, 11 den PE-Beitrag und 12 die Quellen.

| Wo finde ich … | Verbindlicher Einstieg |
|---|---|
| Aktive Versionen, Bilanzgrenzen und Fehler | [Methodenstand](METHODENSTAND.md) |
| Eingesetzte Dateien und SHA-256 | [Dateimanifest](outputs/konsolidierung/quellen.csv) und [Zustands-IDs](outputs/konsolidierung/herkunft.json) |
| Nationale Originalwerte | [Fundstellen mit Seite und Tabelle](outputs/konsolidierung/fundstellen.csv) und [Quellenschlüssel](../../Daten/sektorenmodell/sources.csv) |
| Gebäude- und Österreichvergleich in TWh/a | [Szenarien](outputs/konsolidierung/szenarienvergleich.csv) |
| Gebäude und MIV in PJ/a | [Referenzrechnung](outputs/konsolidierung/strombilanz_national.csv) |
| Modellierte Anwendungen und verbleibendes Strombudget | [Anwendungen](outputs/konsolidierung/anwendungen_vergleich.csv) und [Budget](outputs/konsolidierung/nutzerstrombudget.csv) |
| Sanierung, Neubau und Heizungswechsel | [Raten](outputs/konsolidierung/massnahmenraten.csv), [Einzelflüsse](outputs/konsolidierung/flaechenstroeme.csv), [Kontrollen](outputs/konsolidierung/flusskontrollen.csv) |
| Energiebeiträge der Zielerreicher | [PE und Strom](outputs/konsolidierung/peq_beitrag.csv) |
| Frühere Rechnungen, Varianten und Viewer | [Archivverzeichnis](archiv/README.md) |

## Aktualisieren

Im Repository mit den Paketen aus requirements.txt sowie den Modellabhängigkeiten (insbesondere SciPy) und einem Python-3-Kernel ausführen.

~~~powershell
python Berechnungen/gebaeudesektormodell/execute_notebook.py
python Berechnungen/gebaeudesektormodell/execute_notebook.py --dashboard
~~~

Erst nach erfolgreicher Analyse das [interne Dashboard-Notebook](Internes_Kalibrierungsdashboard.ipynb) starten. Es prüft das Quellenmanifest. Bei Änderungen oder abgebrochenem Lauf zuerst die Analyse vollständig wiederholen. Die HTML-Datei entsteht aus dashboard_density.js und den geprüften Daten. Bei Änderungen die Quelle bearbeiten, anschließend neu generieren. Das interne Quarto-Profil enthält den Viewer. Die Veröffentlichung bleibt separat.

Die Eingaben des Modellpakets und die publizierten nationalen CSVs bleiben unverändert. Die aktiven Zustände werden in der ersten Codezelle der Analyse festgelegt.

## Quarto und gemeinsame GFZ-Auswertung

Der Bereich **Intern** beginnt mit der [Ergebnisübersicht](../../Kapitel/forschungsstand.qmd). Beim Rendern erzeugt forschungsstand.py die eingebettete Tabelle und zwei Sankeys aus den aktiven Exporten. Der Abgleich mit dem Dashboard verhindert eine Veröffentlichung abweichender PE-Anteile. Die HTML-Ausgaben der Notebooks werden aus dem gespeicherten Stand gelesen. Für neue Zustände zuerst die Analyse und das Dashboard wie oben ausführen. Die beiden Modellnotebooks 02/03 bei Raphael ebenfalls auf den aktuellen Lauf prüfen und bei Bedarf mit HTML-Ausgaben für Plotly speichern.

Abschnitt 11 der Analyse ermittelt die Erfüllung je Typ und GFZ-Klasse. gfz_typen.parquet, gfz_gewichte.csv und gfz_zielvergleich.csv unter outputs/konsolidierung versorgen den Viewer. Der Viewer summiert die ausgewählten Typen, die GFZ-Funktion wird dort nicht erneut kalibriert. Die sechs Zeilen von peq_beitrag.csv umfassen drei Kriterien für beide Jahre.

Im Repository-Stamm mit Quarto ausführen.

~~~powershell
quarto render --profile intern --to html --no-execute
quarto render --profile publikation --to html --no-execute
~~~

Die Besprechungsfassung liegt in _book/Kapitel/forschungsstand.html, die Fassung ohne Forschungsnotebooks in _publication/index.html. Vor einer Veröffentlichung das passende Profil wählen und veraltete Ausgabestände getrennt aufbewahren. Ein öffentlich veröffentlichtes internes Profil ist ohne Zugangsbeschränkung lesbar.
