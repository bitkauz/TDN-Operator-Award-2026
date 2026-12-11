# TDN Operator Award 2026

Anerkennungsdiplome für die Funkoperatoren des Amateurfunk-Award-Projekts zum Tag der Niedersachsen 2026 in Braunschweig.

## v0.2.1 – Teststand

Helles Blau/Weiß/Gold, Titel „Operator Award“, neutraler Schriftzug „Tag der Niedersachsen 2026 – Braunschweig“, Original-Logos DARC/H73 nach Freigabe, historische Burglöwen-Illustration und Stadt-/Antennenmotiv. Keine Hoheitszeichen, keine nachgebildeten Signets, keine schwarz-rot-goldenen Schmuckelemente, kein QR-Code. DIN A4 quer; PDF und PNG mit 300 dpi; identisches Design. Unterschrift Chris R. Brose, DM5CB (Allura vorgesehen, lokal noch Ersatzschrift). Gold/Silber/Bronze und tatsächliche Kategoriesiege werden dynamisch ausgewiesen.

## GitHub Pages

In [Settings → Pages](https://github.com/bitkauz/TDN-Operator-Award-2026/settings/pages) „Deploy from a branch“ wählen, Branch `main`, Ordner `/docs` und speichern. Die erwartete URL lautet https://bitkauz.github.io/TDN-Operator-Award-2026/ . Die Aktivierung muss im Repository erfolgen.

`docs/index.html` enthält die mobile Rangliste, Rufzeichensuche, Kategorien, Siegertreppchen und separate Downloadlinks. `docs/data/operators.json` enthält nur aggregierte Operator-Statistiken. `docs/data/downloads.json` ist die Freigabeliste. PDF nach `docs/diplomas/print/`, PNG nach `docs/diplomas/digital/`; siehe [Veröffentlichungsanleitung](docs/diplomas/README.md). Derzeit keine Diplome öffentlich freigegeben.

## Generator

`python -m pip install -r generator/requirements.txt` und `python generator/generate.py` erzeugen vier Testdiplome (DM5CB, DM5MA, DM5ME, DK7AC), sobald die lokalen Grafiken in `generator/assets/` liegen. `TDN_LATO_DIR` verweist auf Lato-Regular.ttf, Lato-Bold.ttf und Lato-Heavy.ttf; `TDN_ALLURA_FONT` optional auf eine separat bezogene Allura-TTF. Die Grafiken verbleiben bis zur Freigabe lokal; die Bildmotive sind Rasterillustrationen, keine Vektorgrafiken. Testausgaben sind nicht zur Veröffentlichung freigegeben.

## Auswertung

Quelle: [QSL-Auswertung](https://github.com/bitkauz/QSL-Auswertung/blob/main/qsos.json). Vorläufiger Zeitraum 01.04.–30.06.2026 (UTC): 11.262 QSOs, davon 14 ohne Operator; 152 außerhalb des Zeitraums ausgeschlossen. 14 identifizierte Operatoren. Ranglisten nach Anzahl, gleiche Werte erhalten denselben Rang; Nullwerte in Einzelkategorien ohne Rang. Gegenstationen und Bänder normalisiert, leere Werte ausgeschlossen. Sprechfunk: FM, SSB, USB, LSB; CW: CW, A1A; Digital: FT8, FT4, FT2, MFSK, RTTY, PSK. `python tools/aggregate.py qsos.json operators.json` erzeugt Generator-Eingabedaten.

## Freigabe

Vor Veröffentlichung Auswertungszeitraum, Operator-Zuordnungen, Logo-/Motivnutzung, Unterschrift und Ausstellungsdatum bestätigen. Danach alle Diplome final erzeugen, hochladen und Downloadmanifest aktualisieren. Bis dahin bleibt die Rangliste vorläufig.

### Änderung v0.2.1

H73-Logo im Diplomkopf um rund 42 % vergrößert. Die Website bleibt unverändert auf v0.2.0.


## v1.0.0-RC2 – Technische Freigabevorbereitung

Das Layout v0.2.1 ist gestalterisch freigegeben und bleibt unverändert. Die Freigabe der Auswertung, der Grafik-/Logonutzung und das tatsächliche Ausstellungsdatum sind davon getrennt. Es wurden noch keine finalen Diplome veröffentlicht.

- `tools/setup_allura.py`: bezieht die unveränderte Allura-Schrift und OFL-Lizenz aus Google Fonts über festgelegte Git-Blob-IDs und prüft die Integrität. Die Schriftdatei wird nur lokal abgelegt.
- `tools/prepare_drafts.py`: prüft die aggregierte Rangliste und erstellt die vollständigen 14 Generator-Datensätze.
- `generator/generate.py`: Standard bleibt Testmodus. Finalmodus erfordert Allura, explizite Bestätigung von Daten und Bildrechten sowie ein gültiges Ausstellungsdatum.
- `tools/stage_release.py`: prüft den vollständigen finalen Satz (A4 quer, keine Testkennzeichnung, Allura eingebettet, PDF/PNG-Pixelgleichheit und 300 dpi), legt ein lokales Bereitstellungspaket mit SHA-256-Prüfsummen und Downloadmanifest an. Kein automatischer Upload.

### Ablauf nach ausdrücklicher Freigabe

1. Lokale Grafikdateien wie bisher bereitstellen und Python-Abhängigkeiten installieren.
2. `python tools/setup_allura.py .local/fonts` ausführen und die Umgebungsvariable `TDN_ALLURA_FONT` auf die ausgegebene TTF-Datei setzen.
3. `python tools/prepare_drafts.py docs/data/operators.json .local/operators.json` ausführen.
4. Eine Kopie der nachweislich freigegebenen Rangliste in `.local/approved-ranking.json` anlegen und dort `status: "approved"` und `issue_date: "YYYY-MM-DD"` (bestätigtes Ausstellungsdatum im ISO-Format) setzen. Bei Änderungen der Daten die Generator-Eingabedaten erneut aus dieser Kopie erzeugen.
5. `python generator/generate.py .local/operators.json .local/final --final --issue-date YYYY-MM-DD --approved-data --approved-assets` ausführen (Datum durch das bestätigte Ausstellungsdatum ersetzen).
6. `python tools/stage_release.py .local/final .local/approved-ranking.json .local/staging` ausführen. Die geprüften Dateien anschließend gemeinsam nach `docs/` übernehmen und auf GitHub Pages veröffentlichen.

**Prüfstatus RC1:** Alle 14 vorhandenen PDF/PNG-Paare lokal auf A4-Format, Seitenanzahl, 3508 × 2481 Pixel, 300 dpi, Testkennzeichnung und pixelidentische PDF-Rasterung geprüft. 11.248 persönlich zugeordnete QSOs plus 14 ohne Operator ergeben 11.262 QSOs im angesetzten Zeitraum. Der neue RC2-Finalmodus wurde noch nicht mit Allura ausgeführt, da der lokale Font-Download in der Arbeitsumgebung nicht möglich war.


## v1.0.0-RC3 – Konsistenz und automatisierte Tests

- Das freigegebene Layout v0.2.1 bleibt unverändert. Die Allura-Unterschrift wird bei Bedarf auf die vorhandene Breite eingepasst.
- Generator und Releaseprüfung vergleichen pro Operator einen SHA-256-Fingerabdruck der verwendeten Ranglistendaten, den Auswertungszeitraum und das gemeinsame Ausstellungsdatum. Bei Abweichung wird die Bereitstellung abgebrochen.
- Website v0.3.0: Downloads nur bei bestätigter Rangliste, freigegebenem Manifest und identischem Ausstellungsdatum.
- GitHub Actions führt einen vollständigen Testlauf mit 14 synthetischen Grafik-Platzhalter-Diplomen und der originalen Allura-Schrift aus, prüft die PDF/PNG-Paare und testet die Sperren für fehlende Freigaben, falsches Datum, abweichende Daten und fehlende Dateien. Es erfolgt kein Upload von Diplomen, Logos oder Schriftdateien.
- Die Produktionsfreigaben bleiben offen. Ausstellungsdatum 11.12.2026 ist bislang ein Vorschlag. Die automatisierten Tests bestätigen nicht die Rechte an Grafiken oder die offizielle Gültigkeit der Rangliste.

## Produktionsfreigabe 11.12.2026

Die Award-Leitung hat die Auswertung (01.04.–30.06.2026), die Nutzung der vier Bilddateien sowie die öffentliche Bereitstellung aller 14 Diplome bestätigt. Ausstellungsdatum ist verbindlich der 11.12.2026. Die exakten Quellstände und Prüfsummen sind in `release/approval.json` hinterlegt. Die Produktions-Action erzeugt die PDFs und PNGs mit Allura, prüft sie und übernimmt alle 28 Dateien samt Downloadmanifest in einem Commit. Die Version v1.0.0 wird erst bei erfolgreicher Veröffentlichung der Dateien getaggt. GitHub Pages muss separat erreichbar sein; bei branchbasierter Bereitstellung kann nach einem Actions-Commit ein weiterer Push erforderlich sein.
