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
