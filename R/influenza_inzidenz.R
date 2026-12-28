# Beispielstudie: Anzahl von E-Rezepten als Surrogatparameter für die Inzidenz von Influenza
#
# Bereitet den mit python/erezept_datensatz.py erstellten E-Rezept-Datensatz
# exemplarisch für die Berechnung einer regionalen, wöchentlichen Influenza-Inzidenz vor.
# Identifiziert werden Verordnungen der Neuraminidasehemmer Oseltamivir und Zanamivir.
#
# Hinweis: Die E-Rezept-Beispieldaten sind Testdaten. Die Ergebnisse sind daher nicht
# inhaltlich interpretierbar, sondern zeigen nur die technische Umsetzbarkeit.
#
# Code zur Masterarbeit (TU Berlin, 2026). Getestet mit R 4.5.1.

library(readxl)
library(dplyr)
library(lubridate)
library(stringr)

# Daten einlesen ------------------------------------------------------------
# E-Rezept-Datensatz (Ausgabe des Python-Skripts) und Tabelle mit Einwohnerzahlen je PLZ
# (Spalten: plz, einwohner; Quelle: suche-postleitzahl.org, siehe data/README.md)
rezepte   <- read_excel("output/erezept_gesamt.xlsx")
einwohner <- read_excel("data/plz_einwohner.xls")

# PZN und PLZ als Text mit führenden Nullen behandeln
rezepte <- rezepte %>%
  mutate(pzn     = str_pad(as.character(pzn), 8, pad = "0"),
         pat_plz = str_pad(as.character(pat_plz), 5, pad = "0"))

# PZN der Arzneimittel mit Oseltamivir und Zanamivir (Quelle: AMIce, BfArM)
ziel_pzns <- c("15815825", "16597000", "00577372", "16802799", "16742904", "16740851",
               "16742896", "02948625", "02949599", "07797094", "00890287", "16626055",
               "05500492", "16674746")

# Datenbereinigung -----------------------------------------------------------
# nur Rezepte mit gültigem Ausstellungsdatum und PLZ
rezepte_clean <- rezepte %>%
  filter(!is.na(ausstellungsdatum), !is.na(pat_plz)) %>%
  filter(str_length(pat_plz) >= 3)

# Auswahl der Influenza-Verdachtsfälle über PZN sowie Wirkstoff- und Freitextangaben
influenza_faelle <- rezepte_clean %>%
  filter(pzn %in% ziel_pzns |
         str_detect(ws_text, regex("Oseltamivir|Zanamivir", ignore_case = TRUE)) |
         str_detect(freitextverordnung, regex("Oseltamivir|Zanamivir", ignore_case = TRUE)))

# Zeitliche und räumliche Aggregation ---------------------------------------
# Datum in Kalenderwoche und Jahr umwandeln; Regionen über die ersten drei Ziffern der PLZ
influenza_faelle <- influenza_faelle %>%
  mutate(woche = isoweek(ymd(ausstellungsdatum)),
         jahr  = year(ymd(ausstellungsdatum)),
         plz3  = str_sub(pat_plz, 1, 3))

# Fälle pro Woche und Region
wochen_region <- influenza_faelle %>%
  group_by(jahr, woche, plz3) %>%
  summarise(faelle = n(), .groups = "drop")

# Inzidenz pro 100.000 Einwohner ---------------------------------------------
einwohner <- einwohner %>%
  mutate(plz3      = str_sub(str_pad(as.character(plz), 5, pad = "0"), 1, 3),
         einwohner = as.numeric(einwohner))

inzidenz <- wochen_region %>%
  left_join(einwohner %>% group_by(plz3) %>% summarise(einwohner = sum(einwohner)),
            by = "plz3") %>%
  mutate(inzidenz_100k = (faelle / einwohner) * 100000)

print(inzidenz)
