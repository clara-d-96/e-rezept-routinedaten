"""
Aufbau eines Beispieldatensatzes aus E-Rezept-FHIR-Daten (XML).

Das Skript durchsucht einen Ordner (inkl. Unterordnern) nach XML-Dateien mit
E-Rezept-Beispieldaten, liest die relevanten Datenfelder der FHIR-Profile per
XPath aus und führt alle Teildatensätze, die zur selben Verschreibungs-ID
(PrescriptionId) gehören, zu einem Gesamtdatensatz zusammen.

Code zur Masterarbeit "Erkenntnisgewinne und mögliche Potenziale der durch das
E-Rezept prozessproduzierten Routinedaten" (TU Berlin, 2026).
"""

import argparse
import os

import pandas as pd
from lxml import etree


def find_xml(root_folder):
    """Gibt eine Liste aller XML-Dateien in root_folder (rekursiv) zurück."""
    erp_xml = []
    for root, _, files in os.walk(root_folder):
        for file in files:
            if file.endswith(".xml"):
                erp_xml.append(os.path.join(root, file))
    print(f"{len(erp_xml)} XML-Dateien gefunden.")
    return erp_xml


def parse_fhir_xml(pfad):
    with open(pfad, "rb") as f:  # öffnet Datei im Binary-Modus (wandelt Zeichen nicht direkt in Strings um)
        tree = etree.parse(f)  # liest Datei ein und erzeugt ein tree-Objekt (strukturierter XML -Baum)

    folder = os.path.basename(os.path.dirname(pfad))  # extrahiert letzten Ordnernamen aus diesem Pfad

    ns = {
        "fhir": "http://hl7.org/fhir"
    }  # erstellt Namespace-Dictionary, um mit XPath-Abfragen auf FHIR -XML -Daten zugreifen zu können
    entry = {  # spätere Variablen für den Dataframe
        "file": os.path.basename(pfad),
        "folder": folder,
        "prescription_id": None,
        # Variablen erstellen
        # KBV_PR_FOR_Patient
        "identifier_typ": None,
        "kvid": None,
        "kvk_typ": None,
        "kvk": None,
        "pat_nachname": None,
        "pat_vorsatzwort": None,
        "pat_vorname": None,
        "pat_name_praefix": None,
        "pat_name_praefix_typ": None,
        "pat_geburtsdatum": None,
        "pat_grund_kein_geburtsdatum": None,
        "pat_strasse": None,
        "pat_hausnr": None,
        "pat_adresszusatz": None,
        "pat_stadt": None,
        "pat_plz": None,
        "pat_land": None,
        "pat_postfach": None,
        "pat_postfach_stadt": None,
        "pat_postfach_plz": None,
        "pat_postfach_country": None,
        # KBV_PR_FOR_Coverage
        "besondere_personengruppe": None,
        "dmp_kennzeichen": None,
        "versichertenart": None,
        "wop": None,
        "kostentraegertyp": None,
        "versicherunsschutz_ende": None,
        "iknr_kostentraeger_alternativeid": None,
        "iknr_kostentraeger": None,
        "kostentraegername": None,
        # KBV_PR_FOR_PractitionerRole
        "asv_teamnr": None,
        # KBV_PR_FOR_Organization
        "iknr": None,
        "bsnr": None,
        "kzvabrechnungsnr": None,
        "telematik_id": None,
        "standortnr": None,
        "organisation_name": None,
        "telefonnr": None,
        "fax": None,
        "email": None,
        "org_strasse": None,
        "org_hausnr": None,
        "org_adresszusatz": None,
        "org_stadt": None,
        "org_plz": None,
        "org_land": None,
        # KBV_PR_ERP_Bundle
        "datum_technische_erstellung": None,
        # KBV_PR_ERP_Composition
        "rechtsgrundlage": None,
        "pkv_tarif": None,
        "datum": None,
        "pruefnr": None,
        # KBV_PR_ERP_Prescription
        "zuzahlungsstatus": None,
        "notdienstgebuehr": None,
        "ser": None,
        "unfallkennzeichen": None,
        "unfallbetrieb": None,
        "unfalltag": None,
        "mehrfachverordnung_kennzeichen": None,
        "mehrfachverordnung_zaehler": None,
        "mehrfachverordnung_nenner": None,
        "zeitraum_start": None,
        "zeitraum_ende": None,
        "mehrfachverordung_id": None,
        "verschreiber_id": None,
        "ausstellungsdatum": None,
        "abgabehinweis": None,
        "dosierungskennzeichen": None,
        "dosieranweisung": None,
        "gebrauchsanweisung_rezeptur": None,
        "anzahl_packungen": None,
        "anzahl_packungen_einheit": None,
        "aut_idem": None,
        # KBV_PR_ERP_PracticeSupply
        "sb_kostentraeger_ik": None,
        "sb_kostentraeger_name": None,
        "sb_kostentraegertyp_name": None,
        "sb_anzahl_packungen": None,
        "sb_anzahl_packungen_einheit": None,
        "sb_ausstellungsdatum": None,
        # KBV_PR_ERP_Medication_PZN
        "normgroesse": None,
        "arzneimittelkategorie": None,
        "impfstoff": None,
        "pzn": None,
        "handelsname": None,
        "darreichungsform": None,
        "anzeige_darreichungsform": None,
        "packungsgroesse": None,
        "packungsgroesse_einheit": None,
        "nenner": None,
        "pzn_ask": None,
        "pzn_bestandteil": None,
        "pzn_zahlenwert": None,
        "pzn_einheit": None,
        "pzn_bezugsmenge": None,
        "pzn_einheit_bezugsmenge": None,
        "pzn_chargennr": None,
        "pzn_charge_ablaufdatum": None,
        # KBV_PR_ERP_Medication_Ingredient
        "ws_normgroesse": None,
        "ws_arzneimittelkategorie": None,
        "ws_impfstoff": None,
        "ws_darreichungsform": None,
        "ws_packungsgroesse": None,
        "ws_packungsgroesse_einheit": None,
        "ws_nenner": None,
        "ws_ask": None,
        "ws_text": None,
        "ws_zahlenwert": None,
        "ws_zahlenwert_einheit": None,
        "ws_bezugsmenge": None,
        "ws_bezugsmenge_einheit": None,
        "ws_chargennr": None,
        "ws_charge_ablaufdatum": None,
        # KBV_PR_ERP_Medication_Compounding
        "rezeptur_arzneimittelkategorie": None,
        "rezeptur_impfstoff": None,
        "rezeptur_herstellungsanweidung": None,
        "rezeptur_verpackung": None,
        "rezeptur_darreichungsform": None,
        "rezeptur_gesamtmenge": None,
        "rezeptur_gesamtmenge_einehit": None,
        "rezeptur_bezugsmenge": None,
        "rezeptur_ws_darreichungsform": None,
        "rezeptur_ws_pzn": None,
        "rezeptur_ws_bezeichnung": None,
        "rezeptur_ws_freitext": None,
        "rezeptur_ws_menge": None,
        "rezeptur_ws_menge_einheit": None,
        "rezeptur_ws_bezugsmenge": None,
        "rezeptur_chargennr": None,
        "rezeptur_charge_ablaufdatum": None,
        # KBV_PR_ERP_Medication_FreeText
        "ft_arzneimittelkategorie": None,
        "ft_impfstoff": None,
        "ft_kennzeichen": None,
        "freitextverordnung": None,
        "ft_darreichungsform": None,
        "ft_chargennummer": None,
        "ft_charge_ablaufdatum": None,
        # GEM_ERP_PR_MedicationDispense
        "subject_identifier": None,
        "telematik_id_identifier": None,
        "quantity": None,
        "when_handed_over": None,
        "dosage_instruction": None,
        "was_substituted": None,
        # GEM_ERP_PR_Medication
        "gem_pzn": None,
        "gem_atc_de": None,
        "gem_ask": None,
        "gem_snomed": None,
        "gem_medication_text": None,
        "gem_form_edqm": None,
        "gem_form_edqm_display": None,
        "gem_form_snomed": None,
        "gem_form_snomed_display": None,
        "gem_form_kbv": None,
        "gem_form_text": None,
        "gem_packaging_size": None,
        "gem_packaging_size_unit": None,
        "gem_ingredient_text": None,
        "strength_ingredient": None,
        "unit_ingredient": None,
        # GEM_ERP_PR_Composition
        "quittung_telematik_id": None,
        "quittung_date": None,
    }

    # Variablen befüllen

    # PrescriptionId finden
    prescription_id = tree.xpath(
        "//fhir:identifier[fhir:system[contains(@value,'PrescriptionId')]]"
        "/fhir:value/@value|"
        "//fhir:identifier[fhir:system[contains(@value,'PrescriptionId')]]/@value",
        namespaces=ns,
    )
    if prescription_id:
        entry["prescription_id"] = prescription_id[0]

    # KBV_PR_FOR_Patient
    identifier_typ = tree.xpath(
        "//fhir:Patient/fhir:identifier/fhir:type/fhir:coding"
        "[fhir:system/@value='http://fhir.de/CodeSystem/identifier-type-de-basis']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if identifier_typ:
        entry["identifier_typ"] = identifier_typ[0]

    kvid = tree.xpath(
        "//fhir:Patient/fhir:identifier"
        "[fhir:system/@value='http://fhir.de/sid/gkv/kvid-10']/fhir:value/@value|"
        "//fhir:Patient/fhir:identifier[fhir:system/@value='http://fhir.de/sid/gkv/kvid-10']/@value",
        namespaces=ns,
    )
    if kvid:
        entry["kvid"] = kvid[0]

    kvk_typ = tree.xpath(
        "//fhir:Patient/fhir:identifier/fhir:type/fhir:coding"
        "[fhir:system/@value='https://fhir.kbv.de/CodeSystem/KBV_CS_Base_identifier_type']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if kvk_typ:

        entry["kvk_typ"] = kvk_typ[0]

    kvk = tree.xpath(
        "//fhir:Patient/fhir:identifier"
        "[fhir:system/@value='http://fhir.de/sid/gkv/kvk-versichertennummer']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if kvk:
        entry["kvk"] = kvk[0]

    pat_namenszusatz = tree.xpath(
        "//fhir:Patient/fhir:name/fhir:family/fhir:extension"
        "[@url='http://fhir.de/StructureDefinition/humanname-namenszusatz']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if pat_namenszusatz:
        entry["pat_namenszusatz"] = pat_namenszusatz[0]

    pat_nachname = tree.xpath(
        "//fhir:Patient/fhir:name/fhir:family/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/humanname-own-name']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if pat_nachname:
        entry["pat_nachname"] = pat_nachname[0]

    pat_vorsatzwort = tree.xpath(
        "//fhir:Patient/fhir:name/fhir:family/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/humanname-own-prefix']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if pat_vorsatzwort:
        entry["pat_vorsatzwort"] = pat_vorsatzwort[0]

    pat_vorname = tree.xpath("//fhir:Patient/fhir:name/fhir:given/@value", namespaces=ns)
    if pat_vorname:
        entry["pat_vorname"] = pat_vorname[0]

    pat_name_praefix = tree.xpath("//fhir:Patient/fhir:name/fhir:prefix/@value", namespaces=ns)
    if pat_name_praefix:
        entry["pat_name_praefix"] = pat_name_praefix[0]

    pat_name_praefix_typ = tree.xpath(
        "//fhir:Patient/fhir:name/fhir:prefix/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-EN-qualifier']"
        "/fhir:valueCode/@value",
        namespaces=ns,
    )
    if pat_name_praefix_typ:
        entry["pat_name_praefix_typ"] = pat_name_praefix_typ[0]

    pat_geburtsdatum = tree.xpath("//fhir:Patient/fhir:birthDate/@value", namespaces=ns)
    if pat_geburtsdatum:
        entry["pat_geburtsdatum"] = pat_geburtsdatum[0]

    pat_grund_kein_geburtsdatum = tree.xpath(
        "//fhir:Patient/fhir:birthDate/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/data-absent-reason']"
        "/fhir:valueCode/@value",
        namespaces=ns,
    )
    if pat_grund_kein_geburtsdatum:
        entry["pat_grund_kein_geburtsdatum"] = pat_grund_kein_geburtsdatum[0]

    pat_strassenanschrift = tree.xpath(
        "//fhir:Patient/fhir:address" "[fhir:type/@value='both']/fhir:line/@value", namespaces=ns
    )

    if pat_strassenanschrift:
        entry["pat_strassenanschrift"] = pat_strassenanschrift[0]

    pat_strasse = tree.xpath(
        "//fhir:Patient/fhir:address/fhir:line/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-ADXP-streetName']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if pat_strasse:
        entry["pat_strasse"] = pat_strasse[0]

    pat_hausnr = tree.xpath(
        "//fhir:Patient/fhir:address/fhir:line/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-ADXP-houseNumber']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if pat_hausnr:
        entry["pat_hausnr"] = pat_hausnr[0]

    pat_addresszusatz = tree.xpath(
        "//fhir:Patient/fhir:address/fhir:line/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-ADXP-additionalLocator']"
        "/fhir:valueString/@value",
        namespaces=ns,
    )
    if pat_addresszusatz:
        entry["pat_adresszusatz"] = pat_addresszusatz[0]

    pat_stadt = tree.xpath("//fhir:Patient/fhir:address/fhir:city/@value", namespaces=ns)
    if pat_stadt:
        entry["pat_stadt"] = pat_stadt[0]

    pat_plz = tree.xpath("//fhir:Patient/fhir:address/fhir:postalCode/@value", namespaces=ns)

    if pat_plz:
        entry["pat_plz"] = pat_plz[0]

    pat_land = tree.xpath("//fhir:Patient/fhir:address/fhir:country/@value", namespaces=ns)
    if pat_land:
        entry["pat_land"] = pat_land[0]

    pat_postfach = tree.xpath(
        "//fhir:Patient/fhir:address[fhir:type/@value='postal']/fhir:line/@value", namespaces=ns
    )
    if pat_postfach:
        entry["pat_postfach"] = pat_postfach[0]

    pat_postfach_stadt = tree.xpath(
        "//fhir:Patient/fhir:address[fhir:type/@value='postal']/fhir:city/@value", namespaces=ns
    )
    if pat_postfach_stadt:
        entry["pat_postfach_stadt"] = pat_postfach_stadt[0]

    pat_postfach_plz = tree.xpath(
        "//fhir:Patient/fhir:address[fhir:type/@value='postal']/fhir:postalCode/@value", namespaces=ns
    )
    if pat_postfach_plz:
        entry["pat_postfach_plz"] = pat_postfach_plz[0]

    pat_postfach_land = tree.xpath(
        "//fhir:Patient/fhir:address[fhir:type/@value='postal']/fhir:country/@value", namespaces=ns
    )
    if pat_postfach_land:
        entry["pat_postfach_land"] = pat_postfach_land[0]

    # KBV_PR_FOR_Coverage
    besondere_personengruppe = tree.xpath(
        "//fhir:Coverage/fhir:extension"
        "[@url='http://fhir.de/StructureDefinition/gkv/besondere-personengruppe']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if besondere_personengruppe:
        entry["besondere_personengruppe"] = besondere_personengruppe[0]

    dmp_kennzeichen = tree.xpath(
        "//fhir:Coverage/fhir:extension"
        "[@url='http://fhir.de/StructureDefinition/gkv/dmp-kennzeichen']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if dmp_kennzeichen:
        entry["dmp_kennzeichen"] = dmp_kennzeichen[0]

    versicherungsart = tree.xpath(
        "//fhir:Coverage/fhir:extension"
        "[@url='http://fhir.de/StructureDefinition/gkv/versichertenart']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if versicherungsart:
        entry["versicherungsart"] = versicherungsart[0]

    wop = tree.xpath(
        "//fhir:Coverage/fhir:extension[@url='http://fhir.de/StructureDefinition/gkv/wop']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if wop:
        entry["wop"] = wop[0]

    kostentraegertyp = tree.xpath("//fhir:Coverage/fhir:type/fhir:coding/fhir:code/@value", namespaces=ns)

    if kostentraegertyp:
        entry["kostentraegertyp"] = kostentraegertyp[0]

    versicherungsschutz_ende = tree.xpath("//fhir:Coverage/fhir:period/fhir:end/@value", namespaces=ns)
    if versicherungsschutz_ende:
        entry["versicherungsschutz_ende"] = versicherungsschutz_ende[0]

    iknr_kostentraeger_alternativeid = tree.xpath(
        "//fhir:Coverage/fhir:payor/fhir:identifier/fhir:extension"
        "[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_FOR_Alternative_IK']"
        "/fhir:valueIdentifier[fhir:system/@value='http://fhir.de/sid/arge-ik/iknr']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if iknr_kostentraeger_alternativeid:
        entry["iknr_kostentraeger_alternativeid"] = iknr_kostentraeger_alternativeid[0]

    payor_use = tree.xpath("//fhir:Coverage/fhir:payor/fhir:identifier/fhir:use/@value", namespaces=ns)
    if payor_use:
        entry["payor_use"] = payor_use[0]

    iknr_kostentraeger = tree.xpath(
        "//fhir:Coverage/fhir:payor/fhir:identifier"
        "[fhir:system/@value='http://fhir.de/sid/arge-ik/iknr']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if iknr_kostentraeger:
        entry["iknr_kostentraeger"] = iknr_kostentraeger[0]

    kostentraegername = tree.xpath("//fhir:Coverage/fhir:payor/fhir:display/@value", namespaces=ns)
    if kostentraegername:

        entry["kostentraegername"] = kostentraegername[0]

    # KBV_PR_FOR_Practitioner & KBV_PR_FOR_PractitionerRole
    lanr = tree.xpath(
        "//fhir:Practitioner/fhir:identifier"
        "[fhir:system/@value='https://fhir.kbv.de/NamingSystem/KBV_NS_Base_ANR']/"
        "fhir:value/@value",
        namespaces=ns,
    )
    if lanr:
        entry["lanr"] = lanr[0]

    zanr = tree.xpath(
        "//fhir:Practitioner/fhir:identifier"
        "[fhir:system/@value='http://fhir.de/sid/kzbv/zahnarztnummer']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if zanr:
        entry["zanr"] = zanr[0]
    else:
        entry["zanr"] = None

    lei_telematik_id = tree.xpath(
        "//fhir:Practitioner/fhir:identifier"
        "[fhir:system/@value='https://gematik.de/fhir/sid/telematik-id']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if lei_telematik_id:
        entry["lei_telematik_id"] = lei_telematik_id[0]

    lei_familienname = tree.xpath("//fhir:Practitioner/fhir:name/fhir:family/@value", namespaces=ns)
    if lei_familienname:
        entry["lei_familienname"] = lei_familienname[0]

    lei_namenszusatz = tree.xpath(
        "//fhir:Practitioner/fhir:name/fhir:family/fhir:extension"
        "[@url='http://fhir.de/StructureDefinition/humanname-namenszusatz']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if lei_namenszusatz:
        entry["lei_namenszusatz"] = lei_namenszusatz[0]

    lei_nachname = tree.xpath(
        "//fhir:Practitioner/fhir:name/fhir:family/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/humanname-own-name']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if lei_nachname:
        entry["lei_nachname"] = lei_nachname[0]

    lei_vorsatzwort = tree.xpath(
        "//fhir:Practitioner/fhir:name/fhir:family/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/humanname-own-prefix']"
        "/*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if lei_vorsatzwort:
        entry["lei_vorsatzwort"] = lei_vorsatzwort[0]

    lei_vorname = tree.xpath("//fhir:Practitioner/fhir:name/fhir:given/@value", namespaces=ns)
    if lei_vorname:
        entry["lei_vorname"] = lei_vorname[0]

    qualifikation_typ = tree.xpath(
        "//fhir:Practitioner/fhir:qualification/fhir:code/fhir:coding/fhir:system"
        "[@value='https://fhir.kbv.de/CodeSystem/KBV_CS_FOR_Qualification_Type']/../fhir:code/@value",
        namespaces=ns,
    )
    if qualifikation_typ:

        entry["qualifikation_typ"] = qualifikation_typ[0]

    berufsbezeichnung = tree.xpath(
        "//fhir:Practitioner/fhir:qualification/fhir:code/fhir:text/@value", namespaces=ns
    )
    if berufsbezeichnung:
        entry["berufsbezeichnung"] = berufsbezeichnung[0]

    asv_fachgruppennr = tree.xpath(
        "//fhir:Practitioner/fhir:qualification/fhir:code/fhir:coding/fhir:system"
        "[@value='https://fhir.kbv.de/NamingSystem/KBV_NS_FOR_Fachgruppennummer_ASV']/../fhir:code/@value",
        namespaces=ns,
    )
    if asv_fachgruppennr:
        entry["asv_fachgruppennr"] = asv_fachgruppennr[0]
    else:
        entry["asv_fachgruppennr"] = None

    asv_teamnr = tree.xpath(
        "//fhir:PractitionerRole/fhir:organization/fhir:identifier/fhir:value/@value", namespaces=ns
    )
    if asv_teamnr:
        entry["asv_teamnr"] = asv_teamnr[0]

    # KBV_PR_FOR_Organization
    iknr = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:identifier[fhir:system/@value='http://fhir.de/sid/arge-ik/iknr']/fhir:value/@value",
        namespaces=ns,
    )
    if iknr:
        entry["iknr"] = iknr[0]
    else:

        entry["iknr"] = None

    bsnr = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:identifier[fhir:system/@value='https://fhir.kbv.de/NamingSystem/KBV_NS_Base_BSNR']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if bsnr:
        entry["bsnr"] = bsnr[0]
    else:
        entry["bsnr"] = None

    kzv_abrechnungsnr = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:identifier[fhir:system/@value='http://fhir.de/sid/kzbv/kzvabrechnungsnummer']/fhir:value/@value",
        namespaces=ns,
    )
    if kzv_abrechnungsnr:
        entry["kzv_abrechnungsnr"] = kzv_abrechnungsnr[0]
    else:
        entry["kzv_abrechnungsnr"] = None

    telematik_id = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:identifier[fhir:system/@value='https://gematik.de/fhir/sid/telematik-id']/fhir:value/@value",
        namespaces=ns,
    )
    if telematik_id:
        entry["telematik_id"] = telematik_id[0]
    else:

        entry["telematik_id"] = None

    standortnr = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:identifier[fhir:system/@value='http://fhir.de/sid/dkgev/standortnummer']/fhir:value/@value",
        namespaces=ns,
    )
    if standortnr:
        entry["standortnr"] = standortnr[0]
    else:
        entry["standortnr"] = None

    org_name = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:name/@value",
        namespaces=ns,
    )
    if org_name:
        entry["org_name"] = org_name[0]

    telefonnr = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:telecom[fhir:system/@value='phone']/fhir:value/@value",
        namespaces=ns,
    )
    if telefonnr:
        entry["telefonnr"] = telefonnr[0]

    fax = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:telecom[fhir:system/@value='fax']/fhir:value/@value",
        namespaces=ns,
    )
    if fax:
        entry["fax"] = fax[0]

    email = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:telecom[fhir:system/@value='email']/fhir:value/@value",
        namespaces=ns,
    )
    if email:
        entry["email"] = email[0]

    org_strasse = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]/fhir:address/fhir:line/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-ADXP-streetName']/"
        "*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if org_strasse:
        entry["org_strasse"] = org_strasse[0]

    org_hausnr = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]/fhir:address/fhir:line/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-ADXP-houseNumber']/"
        "*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if org_hausnr:
        entry["org_hausnr"] = org_hausnr[0]

    org_adresszusatz = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]/fhir:address/fhir:line/fhir:extension"
        "[@url='http://hl7.org/fhir/StructureDefinition/iso21090-ADXP-additionalLocator']/"
        "*[local-name()='valueString']/@value",
        namespaces=ns,
    )
    if org_adresszusatz:
        entry["org_adresszusatz"] = org_adresszusatz[0]

    org_stadt = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:address/fhir:city/@value",
        namespaces=ns,
    )
    if org_stadt:
        entry["org_stadt"] = org_stadt[0]

    org_plz = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:address/fhir:postalCode/@value",
        namespaces=ns,
    )
    if org_plz:
        entry["org_plz"] = org_plz[0]

    org_land = tree.xpath(
        "//fhir:Organization[fhir:meta/fhir:profile[contains(@value,'KBV_PR_FOR_Organization')]]"
        "/fhir:address/fhir:country/@value",
        namespaces=ns,
    )
    if org_land:
        entry["org_land"] = org_land[0]

    # KBV_PR_ERP_Bundle & KBV_PR_ERP_Composition
    datum_technische_erstellung = tree.xpath(
        "//fhir:Bundle[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Bundle')]]"
        "/fhir:timestamp/@value",
        namespaces=ns,
    )
    if datum_technische_erstellung:
        entry["datum_technische_erstellung"] = datum_technische_erstellung[0]

    rechtsgrundlage = tree.xpath(
        "//fhir:Composition[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Composition')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_FOR_Legal_basis']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if rechtsgrundlage:
        entry["rechtsgrundlage"] = rechtsgrundlage[0]

    pkv_tarif = tree.xpath(
        "//fhir:Composition[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Composition')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_FOR_PKV_Tariff']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if pkv_tarif:
        entry["pkv_tarif"] = pkv_tarif[0]

    datum = tree.xpath(
        "//fhir:Composition[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Composition')]]/fhir:date/@value",
        namespaces=ns,
    )
    if datum:
        entry["datum"] = datum[0]

    # KBV_PR_ERP_Prescription (MedicationRequest)
    zuzahlungsstatus = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension"
        "[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_FOR_StatusCoPayment']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if zuzahlungsstatus:
        entry["zuzahlungsstatus"] = zuzahlungsstatus[0]

    notdienstgebuehr = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension"
        "[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_ERP_EmergencyServicesFee']"
        "/fhir:valueBoolean/@value",
        namespaces=ns,
    )

    if notdienstgebuehr:
        entry["notdienstgebuehr"] = notdienstgebuehr[0]

    ser = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension"
        "[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_FOR_SER']"
        "/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if ser:
        entry["ser"] = ser[0]
    else:
        entry["ser"] = None

    unfallkennzeichen = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Unfallkennzeichen']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if unfallkennzeichen:
        entry["unfallkennzeichen"] = unfallkennzeichen[0]

    unfallbetrieb = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Unfallbetrieb']"
        "/fhir:valueString/@value",
        namespaces=ns,
    )
    if unfallbetrieb:
        entry["unfallbetrieb"] = unfallbetrieb[0]

    unfalltag = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Unfalltag']" "/fhir:valueDate/@value",
        namespaces=ns,
    )
    if unfalltag:
        entry["unfalltag"] = unfalltag[0]

    mv_kennzeichen = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Kennzeichen']"
        "/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if mv_kennzeichen:
        entry["mv_kennzeichen"] = mv_kennzeichen[0]

    mv_zaehler = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Nummerierung']"
        "/fhir:valueRatio/fhir:numerator/fhir:value/@value",
        namespaces=ns,
    )
    if mv_zaehler:
        entry["mv_zaehler"] = mv_zaehler[0]

    mv_nenner = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Nummerierung']"
        "/fhir:valueRatio/fhir:denominator/fhir:value/@value",
        namespaces=ns,
    )
    if mv_nenner:
        entry["mv_nenner"] = mv_nenner[0]

    mv_start = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Zeitraum']"
        "/fhir:valuePeriod/fhir:start/@value",
        namespaces=ns,
    )
    if mv_start:
        entry["mv_start"] = mv_start[0]

    mv_ende = tree.xpath(
        "//fhir:MedicationRequest/fhir:extension/fhir:extension[@url='Zeitraum']"
        "/fhir:valuePeriod/fhir:end/@value",
        namespaces=ns,
    )
    if mv_ende:
        entry["mv_ende"] = mv_ende[0]

    ausstellungsdatum = tree.xpath("//fhir:MedicationRequest/fhir:authoredOn/@value", namespaces=ns)
    if ausstellungsdatum:
        entry["ausstellungsdatum"] = ausstellungsdatum[0]

    abgabehinweis = tree.xpath("//fhir:MedicationRequest/fhir:note/fhir:text/@value", namespaces=ns)
    if abgabehinweis:
        entry["abgabehinweis"] = abgabehinweis[0]

    dosierungskennzeichen = tree.xpath(
        "//fhir:MedicationRequest/fhir:dosageInstruction/fhir:extension/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if dosierungskennzeichen:
        entry["dosierungskennzeichen"] = dosierungskennzeichen[0]

    dosieranweisung = tree.xpath(
        "//fhir:MedicationRequest/fhir:dosageInstruction/fhir:text/@value", namespaces=ns
    )
    if dosieranweisung:
        entry["dosieranweisung"] = dosieranweisung[0]

    gebrauchsanweisung_rezeptur = tree.xpath(
        "//fhir:MedicationRequest/fhir:dosageInstruction/fhir:patientInstruction/@value", namespaces=ns
    )
    if gebrauchsanweisung_rezeptur:
        entry["gebrauchsanweisung_rezeptur"] = gebrauchsanweisung_rezeptur[0]

    anzahl_packungen = tree.xpath(
        "//fhir:MedicationRequest/fhir:dispenseRequest/fhir:quantity/fhir:value/@value", namespaces=ns
    )
    if anzahl_packungen:

        entry["anzahl_packungen"] = anzahl_packungen[0]

    aut_idem = tree.xpath(
        "//fhir:MedicationRequest/fhir:substitution/fhir:allowedBoolean/@value", namespaces=ns
    )
    if aut_idem:
        entry["aut_idem"] = aut_idem[0]

    # KBV_PR_ERP_PracticeSupply
    sb_kostentraeger_ik = tree.xpath(
        "//fhir:SupplyRequest/fhir:extension/fhir:extension/fhir:IK/fhir:valueIdentifier"
        "[fhir:system='http://fhir.de/sid/arge-ik/iknr']"
        "/fhir:value/@value",
        namespaces=ns,
    )
    if sb_kostentraeger_ik:
        entry["sb_kostentraeger_ik"] = sb_kostentraeger_ik[0]
    else:
        entry["sb_kostentraeger_ik"] = None

    sb_name = tree.xpath(
        "//fhir:SupplyRequest/fhir:extension/fhir:extension/fhir:Name"
        "[@url='Name']/fhir:valueString/@value",
        namespaces=ns,
    )
    if sb_name:
        entry["sb_name"] = sb_name[0]
    else:
        entry["sb_name"] = None

    sb_kostentraegertyp = tree.xpath(
        "//fhir:SupplyRequest/fhir:extension/fhir:extension/fhir:Kostentraegertyp"
        "[@url='Kostentraegertyp']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )

    if sb_kostentraegertyp:
        entry["sb_kostentraegertyp"] = sb_kostentraegertyp[0]
    else:
        entry["sb_kostentraegertyp"] = None

    sb_anzahl_packungen = tree.xpath("//fhir:SupplyRequest/fhir:quantity/fhir:value/@value", namespaces=ns)
    if sb_anzahl_packungen:
        entry["sb_anzahl_packungen"] = sb_anzahl_packungen[0]
    else:
        entry["sb_anzahl_packungen"] = None

    sb_ausstellungsdatum = tree.xpath("//fhir:SupplyRequest/fhir:authoredOn/@value", namespaces=ns)
    if sb_ausstellungsdatum:
        entry["sb_ausstellungsdatum"] = sb_ausstellungsdatum[0]
    else:
        entry["sb_ausstellungsdatum"] = None

    # KBV_PR_ERP_Medication_PZN
    normgroesse = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:extension[@url='http://fhir.de/StructureDefinition/normgroesse']"
        "/fhir:valueCode/@value",
        namespaces=ns,
    )
    if normgroesse:
        entry["normgroesse"] = normgroesse[0]

    arzneimittelkategorie = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_ERP_Medication_Category']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if arzneimittelkategorie:
        entry["arzneimittelkategorie"] = arzneimittelkategorie[0]

    impfstoff = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_ERP_Medication_Vaccine']"
        "/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if impfstoff:
        entry["impfstoff"] = impfstoff[0]

    pzn = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:code/fhir:coding[fhir:system/@value='http://fhir.de/CodeSystem/ifa/pzn']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if pzn:
        entry["pzn"] = pzn[0]

    handelsname_pzn = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:code/fhir:text/@value",
        namespaces=ns,
    )
    if handelsname_pzn:
        entry["handelsname_pzn"] = handelsname_pzn[0]

    darreichungsform = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:form/fhir:coding/fhir:code/@value",
        namespaces=ns,
    )
    if darreichungsform:
        entry["darreichungsform"] = darreichungsform[0]

    packungsgroesse = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:amount/fhir:numerator/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_PackagingSize']/fhir:valueString/@value",
        namespaces=ns,
    )
    if packungsgroesse:
        entry["packungsgroesse"] = packungsgroesse[0]

    packungsgroesse_einheit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:amount/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if packungsgroesse_einheit:
        entry["packungsgroesse_einheit"] = packungsgroesse_einheit[0]

    pzn_ask = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:ingredient/fhir:itemCodeableConcept/fhir:coding"
        "[fhir:system[@value='http://fhir.de/CodeSystem/ask']]/fhir:code/@value",
        namespaces=ns,
    )
    if pzn_ask:
        entry["pzn_ask"] = pzn_ask[0]
    else:
        entry["pzn_ask"] = None

    pzn_bestandteil = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:ingredient/itemCodeableConcept/fhir:text/@value",
        namespaces=ns,
    )
    if pzn_bestandteil:
        entry["pzn_bestandteil"] = pzn_bestandteil[0]
    else:
        entry["pzn_bestandteil"] = None

    pzn_zahlenwert = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:value/@value",
        namespaces=ns,
    )
    if pzn_zahlenwert:
        entry["pzn_zahlenwert"] = pzn_zahlenwert[0]

    pzn_einheit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if pzn_einheit:
        entry["pzn_einheit"] = pzn_einheit[0]

    pzn_bezugsmenge = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:ingredient/fhir:strength/fhir:denominator/fhir:value/@value",
        namespaces=ns,
    )
    if pzn_bezugsmenge:
        entry["pzn_bezugsmenge"] = pzn_bezugsmenge[0]

    pzn_einheit_bezugsmenge = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:ingredient/fhir:strength/fhir:denominator/fhir:unit/@value",
        namespaces=ns,
    )
    if pzn_einheit_bezugsmenge:
        entry["pzn_einheit_bezugsmenge"] = pzn_einheit_bezugsmenge[0]

    pzn_chargennr = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:batch/fhir:lotNumber/@value",
        namespaces=ns,
    )
    if pzn_chargennr:
        entry["pzn_chargennr"] = pzn_chargennr[0]

    pzn_charge_ablaufdatum = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_PZN')]]"
        "/fhir:batch/fhir:expirationDate/@value",
        namespaces=ns,
    )
    if pzn_charge_ablaufdatum:
        entry["pzn_charge_ablaufdatum"] = pzn_charge_ablaufdatum[0]

    # KBV_PR_ERP_Medication_Ingredient
    ws_normgroesse = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:extension[@url='http://fhir.de/StructureDefinition/normgroesse']/fhir:valueCode/@value",
        namespaces=ns,
    )
    if ws_normgroesse:
        entry["ws_normgroesse"] = ws_normgroesse[0]

    ws_arzneimittelkategorie = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Category']/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if ws_arzneimittelkategorie:
        entry["ws_arzneimittelkategorie"] = ws_arzneimittelkategorie[0]

    ws_impfstoff = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Vaccine']/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if ws_impfstoff:
        entry["ws_impfstoff"] = ws_impfstoff[0]

    ws_darreichungsform = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:form/fhir:text/@value",
        namespaces=ns,
    )
    if ws_darreichungsform:
        entry["ws_darreichungsform"] = ws_darreichungsform[0]
    else:
        entry["ws_darreichungsform"] = None

    ws_packungsgroesse = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:amount/fhir:numerator/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_PackagingSize']/fhir:valueString/@value",
        namespaces=ns,
    )

    if ws_packungsgroesse:
        entry["ws_packungsgroesse"] = ws_packungsgroesse[0]

    ws_packungsgroesse_einheit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:amount/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if ws_packungsgroesse_einheit:
        entry["ws_packungsgroesse_einheit"] = ws_packungsgroesse_einheit[0]

    ws_ask = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:ingredient/fhir:itemCodeableConcept/fhir:coding"
        "[fhir:system/@value='http://fhir.de/CodeSystem/ask']/fhir:code/@value",
        namespaces=ns,
    )
    if ws_ask:
        entry["ws_ask"] = ws_ask[0]

    ws_text = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:ingredient/fhir:itemCodeableConcept/fhir:text/@value",
        namespaces=ns,
    )
    if ws_text:
        entry["ws_text"] = ws_text[0]

    ws_zahlenwert = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:value/@value",
        namespaces=ns,
    )
    if ws_zahlenwert:

        entry["ws_zahlenwert"] = ws_zahlenwert[0]

    ws_zahlenwert_einheit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if ws_zahlenwert_einheit:
        entry["ws_zahlenwert_einheit"] = ws_zahlenwert_einheit[0]

    ws_chargenr = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:batch/fhir:lotNumber/@value",
        namespaces=ns,
    )
    if ws_chargenr:
        entry["ws_chargenr"] = ws_chargenr[0]
    else:
        entry["ws_chargenr"] = None

    ws_charge_ablaufdatum = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Ingredient')]]"
        "/fhir:batch/fhir:expirationDate/@value",
        namespaces=ns,
    )
    if ws_charge_ablaufdatum:
        entry["ws_charge_ablaufdatum"] = ws_charge_ablaufdatum[0]
    else:
        entry["ws_charge_ablaufdatum"] = None

    # KBV_PR_ERP_Medication_Compounding

    rezeptur_arzneimittelkategorie = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Category']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )
    if rezeptur_arzneimittelkategorie:
        entry["rezeptur_arzneimittelkategorie"] = rezeptur_arzneimittelkategorie[0]

    rezeptur_impfstoff = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Vaccine']/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if rezeptur_impfstoff:
        entry["rezeptur_impfstoff"] = rezeptur_impfstoff[0]

    rezeptur_herstellungsanweisung = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_CompoundingInstruction']/fhir:valueString/@value",
        namespaces=ns,
    )
    if rezeptur_herstellungsanweisung:
        entry["rezeptur_herstellungsanweisung"] = rezeptur_herstellungsanweisung[0]
    else:
        entry["rezeptur_herstellungsanweisung"] = None

    rezeptur_verpackung = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Packaging']/fhir:valueString/@value",
        namespaces=ns,
    )
    if rezeptur_verpackung:
        entry["rezeptur_verpackung"] = rezeptur_verpackung[0]

    rezeptur_name = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:code/fhir:text/@value",
        namespaces=ns,
    )
    if rezeptur_name:
        entry["rezeptur_name"] = rezeptur_name[0]

    rezeptur_darreichungsform = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:form/fhir:text/@value",
        namespaces=ns,
    )
    if rezeptur_darreichungsform:
        entry["rezeptur_darreichungsform"] = rezeptur_darreichungsform[0]

    rezeptur_gesamtmenge = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:amount/fhir:numerator/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition"
        "/KBV_EX_ERP_Medication_PackagingSize']/fhir:valueString/@value",
        namespaces=ns,
    )
    if rezeptur_gesamtmenge:
        entry["rezeptur_gesamtmenge"] = rezeptur_gesamtmenge[0]

    rezeptur_gesamtmenge_einheit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:amount/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if rezeptur_gesamtmenge_einheit:
        entry["rezeptur_gesamtmenge_einheit"] = rezeptur_gesamtmenge_einheit[0]

    rezeptur_ws_darreichungsform = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:ingredient/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Ingredient_Form']/fhir:valueString/@value",
        namespaces=ns,
    )
    if rezeptur_ws_darreichungsform:
        entry["rezeptur_ws_darreichungsform"] = rezeptur_ws_darreichungsform[0]
    else:
        entry["rezeptur_ws_darreichungsform"] = None

    rezeptur_ws_pzn = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:ingredient/fhir:itemCodeableConcept/fhir:coding"
        "[fhir:system/@value='http://fhir.de/CodeSystem/ifa/pzn']/fhir:code/@value",
        namespaces=ns,
    )
    if rezeptur_ws_pzn:
        entry["rezeptur_ws_pzn"] = rezeptur_ws_pzn[0]
    else:
        entry["rezeptur_ws_pzn"] = None

    rezeptur_ws_bezeichnung = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:ingredient/fhir:itemCodeableConcept/fhir:text/@value",
        namespaces=ns,
    )
    if rezeptur_ws_bezeichnung:

        entry["rezeptur_ws_bezeichnung"] = rezeptur_ws_bezeichnung[0]
    else:
        entry["rezeptur_ws_bezeichnung"] = None

    rezeptur_ws_freitext = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:ingredient/fhir:strength/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/"
        "KBV_EX_ERP_Medication_Ingredient_Amount']/fhir:valueString/@value",
        namespaces=ns,
    )
    if rezeptur_ws_freitext:
        entry["rezeptur_ws_freitext"] = rezeptur_ws_freitext[0]

    rezeptur_ws_menge = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:value/@value",
        namespaces=ns,
    )
    if rezeptur_ws_menge:
        entry["rezeptur_ws_menge"] = rezeptur_ws_menge[0]
    else:
        entry["rezeptur_ws_menge"] = None

    rezeptur_ws_menge_einheit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if rezeptur_ws_menge_einheit:
        entry["rezeptur_ws_menge_einheit"] = rezeptur_ws_menge_einheit[0]

    rezeptur_chargennr = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:batch/fhir:lotNumber/@value",
        namespaces=ns,
    )
    if rezeptur_chargennr:
        entry["rezeptur_chargennr"] = rezeptur_chargennr[0]

    rezeptur_charge_ablaufdatum = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_Compounding')]]"
        "/fhir:batch/fhir:expirationDate/@value",
        namespaces=ns,
    )
    if rezeptur_charge_ablaufdatum:
        entry["rezeptur_charge_ablaufdatum"] = rezeptur_charge_ablaufdatum[0]

    # KBV_PR_ERP_Medication_FreeText

    # ft_arzneimittelkategorie_system nur zum Testen
    ft_arzneimittelkategorie_system = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_ERP_Medication_Category']"
        "/fhir:valueCoding/fhir:system/@value",
        namespaces=ns,
    )
    if ft_arzneimittelkategorie_system:
        entry["ft_arzneimittelkategorie_system"] = ft_arzneimittelkategorie_system[0]

    ft_arzneimittelkategorie = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_ERP_Medication_Category']"
        "/fhir:valueCoding/fhir:code/@value",
        namespaces=ns,
    )

    if ft_arzneimittelkategorie:
        entry["ft_arzneimittelkategorie"] = ft_arzneimittelkategorie[0]

    ft_impfstoff = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:extension[@url='https://fhir.kbv.de/StructureDefinition/KBV_EX_ERP_Medication_Vaccine']"
        "/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if ft_impfstoff:
        entry["ft_impfstoff"] = ft_impfstoff[0]

    ft_kennzeichen = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:code/fhir:coding[fhir:system/@value='https://fhir.kbv.de/CodeSystem/KBV_CS_ERP_Medication_Type']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if ft_kennzeichen:
        entry["ft_kennzeichen"] = ft_kennzeichen[0]

    freitextverordnung = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:code/fhir:text/@value",
        namespaces=ns,
    )
    if freitextverordnung:
        entry["freitextverordnung"] = freitextverordnung[0]

    ft_darreichungsform = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:form/fhir:text/@value",
        namespaces=ns,
    )

    if ft_darreichungsform:
        entry["ft_darreichungsform"] = ft_darreichungsform[0]

    ft_chargennr = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:batch/fhir:lotNumber/@value",
        namespaces=ns,
    )
    if ft_chargennr:
        entry["ft_chargennr"] = ft_chargennr[0]

    ft_charge_ablaufdatum = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'KBV_PR_ERP_Medication_FreeText')]]"
        "/fhir:batch/fhir:expirationDate/@value",
        namespaces=ns,
    )
    if ft_charge_ablaufdatum:
        entry["ft_charge_ablaufdatum"] = ft_charge_ablaufdatum[0]

    # GEM_ERP_PR_MedicationDispense

    subject_identifier = tree.xpath(
        "//fhir:MedicationDispense[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_MedicationDispense')]]"
        "/fhir:subject/fhir:identifier"
        "[fhir:system/@value='http://fhir.de/sid/gkv/kvid-10']/fhir:value/@value",
        namespaces=ns,
    )
    if subject_identifier:
        entry["subject_identifier"] = subject_identifier[0]

    telematik_id_identifier = tree.xpath(
        "//fhir:MedicationDispense[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_MedicationDispense')]]"
        "/fhir:performer/fhir:actor"
        "/fhir:identifier[fhir:system/@value='https://gematik.de/fhir/sid/telematik-id']/fhir:value/@value",
        namespaces=ns,
    )
    if telematik_id_identifier:
        entry["telematik_id_identifier"] = telematik_id_identifier[0]

    quantity = tree.xpath(
        "//fhir:MedicationDispense[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_MedicationDispense')]]"
        "/fhir:quantity/fhir:value/@value",
        namespaces=ns,
    )
    if quantity:
        entry["quantity"] = quantity[0]

    when_handed_over = tree.xpath(
        "//fhir:MedicationDispense[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_MedicationDispense')]]"
        "/fhir:whenHandedOver/@value",
        namespaces=ns,
    )
    if when_handed_over:
        entry["when_handed_over"] = when_handed_over[0]

    dosage_instruction = tree.xpath(
        "//fhir:MedicationDispense[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_MedicationDispense')]]"
        "/fhir:dosageInstruction/fhir:text/@value",
        namespaces=ns,
    )
    if dosage_instruction:
        entry["dosage_instruction"] = dosage_instruction[0]

    was_substituted = tree.xpath(
        "//fhir:MedicationDispense[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_MedicationDispense')]]"
        "/fhir:substitution/fhir:wasSubstituted"
        "/@value",
        namespaces=ns,
    )
    if was_substituted:
        entry["was_substituted"] = was_substituted[0]

    # GEM_ERP_PR_Medication

    gem_pzn = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:code/fhir:coding[fhir:system/@value='http://fhir.de/CodeSystem/ifa/pzn']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if gem_pzn:
        entry["gem_pzn"] = gem_pzn[0]

    gem_atc_de = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:code/fhir:coding[fhir:system/@value='http://fhir.de/CodeSystem/bfarm/atc']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if gem_atc_de:
        entry["gem_atc_de"] = gem_atc_de[0]

    gem_ask = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:code/fhir:coding[fhir:system/@value='http://fhir.de/CodeSystem/ask']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if gem_ask:
        entry["gem_ask"] = gem_ask[0]

    gem_snomed = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:code/fhir:coding[fhir:system/@value='http://snomed.info/sct']"
        "/fhir:code/@value",
        namespaces=ns,
    )
    if gem_snomed:
        entry["gem_snomed"] = gem_snomed[0]

    gem_medication_text = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:code/fhir:text/@value",
        namespaces=ns,
    )
    if gem_medication_text:
        entry["gem_medication_text"] = gem_medication_text[0]

    gem_form_edqm = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:coding"
        "[fhir:system/@value='http://standardterms.edqm.eu']/fhir:code/@value",
        namespaces=ns,
    )
    if gem_form_edqm:
        entry["gem_form_edqm"] = gem_form_edqm[0]

    gem_form_edqm_display = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:coding"
        "[fhir:system/@value='http://standardterms.edqm.eu']/fhir:display/@value",
        namespaces=ns,
    )
    if gem_form_edqm_display:
        entry["gem_form_edqm_display"] = gem_form_edqm_display[0]

    gem_form_snomed = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:coding"
        "[fhir:system/@value='http://snomed.info/sct']/fhir:code/@value",
        namespaces=ns,
    )
    if gem_form_snomed:
        entry["gem_form_snomed"] = gem_form_snomed[0]

    gem_form_snomed_display = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:coding"
        "[fhir:system/@value='http://snomed.info/sct']/fhir:display/@value",
        namespaces=ns,
    )
    if gem_form_snomed_display:
        entry["gem_form_snomed_display"] = gem_form_snomed_display[0]

    gem_form_kbv = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:coding"
        "[fhir:system/@value='https://fhir.kbv.de/CodeSystem/KBV_CS_SFHIR_KBV_DARREICHUNGSFORM']/fhir:code/@value",
        namespaces=ns,
    )
    if gem_form_kbv:
        entry["gem_form_kbv"] = gem_form_kbv[0]

    gem_form_kbv_display = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:coding"
        "[fhir:system/@value='https://fhir.kbv.de/CodeSystem/KBV_CS_SFHIR_KBV_DARREICHUNGSFORM']"
        "/fhir:display/@value",
        namespaces=ns,
    )
    if gem_form_kbv_display:
        entry["gem_form_kbv_display"] = gem_form_kbv_display[0]

    gem_form_text = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:form/fhir:text/@value",
        namespaces=ns,
    )
    if gem_form_text:
        entry["gem_form_text"] = gem_form_text[0]

    gem_packaging_size = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:amount/fhir:numerator/fhir:extension"
        "[@url='https://gematik.de/fhir/epa-medication/StructureDefinition/medication-packaging-size-extension']"
        "/fhir:valueString/@value",
        namespaces=ns,
    )
    if gem_packaging_size:
        entry["gem_packaging_size"] = gem_packaging_size[0]

    gem_packaging_size_unit = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:amount/fhir:numerator"
        "/fhir:unit/@value",
        namespaces=ns,
    )
    if gem_packaging_size_unit:
        entry["gem_packaging_size_unit"] = gem_packaging_size_unit[0]

    gem_ingredient_text = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]/fhir:ingredient/fhir:text/@value",
        namespaces=ns,
    )
    if gem_ingredient_text:
        entry["gem_ingredient_text"] = gem_ingredient_text[0]

    strength_ingredient = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:value/@value",
        namespaces=ns,
    )

    if strength_ingredient:
        entry["strength_ingredient"] = strength_ingredient[0]

    unit_ingredient = tree.xpath(
        "//fhir:Medication[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Medication')]]"
        "/fhir:ingredient/fhir:strength/fhir:numerator/fhir:unit/@value",
        namespaces=ns,
    )
    if unit_ingredient:
        entry["unit_ingredient"] = unit_ingredient[0]

    # GEM_ERP_PR_Composition

    quittung_telematik_id = tree.xpath(
        "//fhir:Composition[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Composition')]]"
        "/fhir:extension[@url='https://gematik.de/fhir/erp/StructureDefinition/GEM_ERP_EX_Beneficiary']"
        "/fhir:valueIdentifier[fhir:system/@value='https://gematik.de/fhir/sid/telematik-id']/fhir:value/@value",
        namespaces=ns,
    )
    if quittung_telematik_id:
        entry["quittung_telematik_id"] = quittung_telematik_id[0]

    quittung_date = tree.xpath(
        "//fhir:Composition[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Composition')]]/fhir:date/@value",
        namespaces=ns,
    )
    if quittung_date:
        entry["quittung_date"] = quittung_date[0]

    # GEM_ERP_PR_Task

    task_workflow_type = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]"
        "/fhir:extension/fhir:valueCoding[fhir:system/@value='https://gematik.de/fhir/erp/CodeSystem"
        "/GEM_ERP_CS_FlowType']/fhir:code/@value",
        namespaces=ns,
    )
    if task_workflow_type:
        entry["task_workflow_type"] = task_workflow_type[0]

    task_accept_date = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]"
        "/fhir:extension[@url='https://gematik.de/fhir/erp/StructureDefinition"
        "/GEM_ERP_EX_AcceptDate']/fhir:valueDate/@value",
        namespaces=ns,
    )
    if task_accept_date:
        entry["task_accept_date"] = task_accept_date[0]

    task_expiry_date = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]"
        "/fhir:extension[@url='https://gematik.de/fhir/erp/StructureDefinition"
        "/GEM_ERP_EX_ExpiryDate']/fhir:valueDate/@value",
        namespaces=ns,
    )
    if task_expiry_date:
        entry["task_expiry_date"] = task_expiry_date[0]

    task_last_dispense = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]"
        "/fhir:extension[@url='https://gematik.de/fhir/erp/StructureDefinition"
        "/GEM_ERP_EX_LastMedicationDispense']/fhir:valueInstant/@value",
        namespaces=ns,
    )
    if task_last_dispense:
        entry["task_last_dispense"] = task_last_dispense[0]

    task_redeemable_eu = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]"
        "/fhir:extension"
        "[@url='https://gematik.de/fhir/erp/StructureDefinition"
        "/GEM_ERP_EX_EU_IS_REDEEMABLE_BY_PROPERTIES']/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if task_redeemable_eu:
        entry["task_redeemable_eu"] = task_redeemable_eu[0]

    task_redeemable_eu_patient_authorization = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]"
        "/fhir:extension[@url='https://gematik.de/fhir/erp/StructureDefinition/"
        "GEM_ERP_EX_EU_IS_REDEEMABLE_BY_PATIENT_AUTHORIZATION']"
        "/fhir:valueBoolean/@value",
        namespaces=ns,
    )
    if task_redeemable_eu_patient_authorization:
        entry["task_redeemable_eu_patient_authorization"] = task_redeemable_eu_patient_authorization[0]

    task_status = tree.xpath(
        "//fhir:Task[fhir:meta/fhir:profile[contains(@value,'GEM_ERP_PR_Task')]]/fhir:status/@value",
        namespaces=ns,
    )
    if task_status:
        entry["task_status"] = task_status[0]

    return entry


def create_dataset(root_folder, output_file):
    """Liest alle XML-Dateien ein, fasst sie pro PrescriptionId zusammen und speichert das Ergebnis."""
    data = []
    for file in find_xml(root_folder):
        try:
            entry = parse_fhir_xml(file)
            if entry.get("prescription_id"):
                data.append(entry)
        except Exception as e:
            print(f"Fehler in der Datei {file}: {e}")

    df = pd.DataFrame(data)
    print(f"Anzahl Zeilen vor dem Zusammenführen: {len(df)}")

    # Teildatensätze (Verordnung, Abgabe, Quittung, Task) desselben E-Rezepts zusammenführen:
    # pro Spalte wird der erste vorhandene Wert übernommen.
    spalten = [c for c in df.columns if c not in ("file", "prescription_id")]
    erp_df = df.groupby("prescription_id").agg({c: "first" for c in spalten}).reset_index()
    print(f"Anzahl E-Rezepte im Gesamtdatensatz: {len(erp_df)}")

    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    erp_df.to_excel(output_file, index=False)
    print(f"Excel-Datei wurde erstellt unter: {output_file}")
    return df, erp_df


def suche_string_in_xml(ordnerpfad, suchbegriff):
    """Hilfsfunktion: listet alle XML-Dateien auf, die einen bestimmten Suchbegriff enthalten."""
    treffer = []
    for root, _, files in os.walk(ordnerpfad):
        for file in files:
            if file.lower().endswith(".xml"):
                dateipfad = os.path.join(root, file)
                try:
                    with open(dateipfad, "r", encoding="utf-8") as f:
                        if suchbegriff in f.read():
                            treffer.append(dateipfad)
                except Exception as e:
                    print(f"Fehler beim Lesen von {dateipfad}: {e}")
    if treffer:
        print(f"String '{suchbegriff}' gefunden in {len(treffer)} Datei(en):")
        for pfad in treffer:
            print(" -", pfad)
    else:
        print(f"String '{suchbegriff}' wurde in keiner Datei gefunden.")
    return treffer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="E-Rezept-Beispieldatensatz aus FHIR-XML-Dateien erstellen")
    parser.add_argument("input_folder", help="Ordner mit den E-Rezept-Beispieldaten (XML)")
    parser.add_argument(
        "-o", "--output", default="output/erezept_gesamt.xlsx", help="Pfad der Excel-Ausgabedatei"
    )
    args = parser.parse_args()
    create_dataset(args.input_folder, args.output)
