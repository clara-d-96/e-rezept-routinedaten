# E-Rezept-Routinedaten

Code zur Masterarbeit **„Erkenntnisgewinne und mögliche Potenziale der durch das E-Rezept prozessproduzierten Routinedaten“** (M. A. Soziologie technikwissenschaftlicher Richtung, TU Berlin, 2026).

Die Arbeit untersucht, welche Daten bei der Ausstellung und Einlösung von E-Rezepten entstehen und inwieweit sie sich für die gesundheitswissenschaftliche Sekundärforschung eignen. Da reale E-Rezept-Daten nicht zugänglich sind, wurde auf Grundlage öffentlich verfügbarer Beispieldaten ein prototypischer Datensatz aufgebaut und anhand von Beispielstudien auf seine Machbarkeit geprüft.

## Inhalt

| Datei | Beschreibung |
|---|---|
| `python/erezept_datensatz.py` | Liest E-Rezept-Beispieldaten im FHIR-Format (XML) ein, extrahiert die Datenfelder der FHIR-Profile von KBV, gematik, ABDA und GKV-Spitzenverband per XPath und führt alle Teildatensätze eines E-Rezepts (Verordnung, Abgabe, Quittung, Task) über die PrescriptionId zu einem Gesamtdatensatz zusammen. |
| `R/influenza_inzidenz.R` | Beispielstudie: Bereitet den Datensatz für die Berechnung einer wöchentlichen, regionalen Influenza-Inzidenz vor (Verordnungen von Oseltamivir und Zanamivir als Surrogatparameter). |
| `data/README.md` | Hinweise zu den verwendeten Datenquellen. |

## Methodisches Vorgehen

1. **Datengrundlage:** öffentliche End-to-End-Beispieldaten von ABDA und gematik (XML, FHIR-Standard)
2. **Datensatzaufbau (Python):** Parsen der verschachtelten XML-Strukturen mit `lxml` und XPath, Aufbau einer Datentabelle mit `pandas`, Zusammenführung der Teildatensätze je Verschreibungs-ID
3. **Beispielanalyse (R):** Datenbereinigung, Identifikation relevanter Verordnungen über PZN und Freitext (`stringr`), zeitliche Aggregation nach Kalenderwoche (`lubridate`), räumliche Aggregation nach PLZ-Region und Berechnung der Inzidenz pro 100.000 Einwohner (`dplyr`)

## Ausführen

```bash
# Python-Abhängigkeiten installieren
pip install -r requirements.txt

# Beispieldaten herunterladen (siehe data/README.md) und Datensatz erstellen
git clone https://github.com/DAV-ABDA/eRezept-Beispiele.git data/eRezept-Beispiele
python python/erezept_datensatz.py data/eRezept-Beispiele -o output/erezept_gesamt.xlsx
```

Anschließend kann `R/influenza_inzidenz.R` aus dem Hauptordner des Repositorys ausgeführt werden (benötigt die R-Pakete `readxl`, `dplyr`, `lubridate` und `stringr` sowie die Einwohnertabelle, siehe `data/README.md`).

## Hinweis

Die Beispieldaten sind Testdaten für Softwareentwickler*innen. Die Auswertungen zeigen daher die **technische Umsetzbarkeit** der Analysen, erlauben aber keine inhaltlichen Aussagen über das Verordnungsgeschehen.

## Werkzeuge

Python 3.13 (pandas, lxml) · R 4.5 (dplyr, lubridate, stringr, readxl)
