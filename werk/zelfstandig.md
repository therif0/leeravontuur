# Zelfstandig verder, tot hoogstens 1.99

**Status:** in aanbouw ("actie" voor alles wat gepland of geparkeerd is, de ontwikkelaar, 22/12/2026).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** alles tot 1.23 is gebouwd; samenvoegen als de CI groen is, dan het verslag voor de ontwikkelaar. Windows voor scholen wacht op de test en de keuzes van de ontwikkelaar.
- **Wat klaar is**, staat afgevinkt in de rij, met het nummer van de pull request.

## Waarvoor we het doen
1. 🧒 **Het testkind** (5de leerjaar) heeft wat het dit jaar nodig heeft, vergeet niets en leert er graag iets bij.
2. 🌍 **Het product** is klaar om te verkopen aan ouders, scholen en coaches, met een demo in een school rond half augustus 2027.

De twee komen om beurten aan bod. Een versie die geen van beide dient, komt er niet.

## De afspraken
- Claude kiest zelf, volgens de aanbevelingen in de werkbestanden, en zet elke keuze onder "Keuzes" in de pull request.
- Wat **privé** is, komt nooit op GitHub: niet in de code, een issue, een pull request of dit bestand.
- Elke versie: een eigen branch op de vorige, de volledige suite met de lange aapjestest, de schermen echt bekeken, een pull request, samenvoegen als
  de CI groen is.
- Een databankmigratie alleen als het echt niet anders kan, en dan eerst op een kopie van echte gegevens. Bewaarde ids en antwoorden blijven altijd.
- De licentiecontrole blijft uit tot de ontwikkelaar ze aanzet.
- Wat geld kost, een account vraagt of op de computer van de ontwikkelaar moet gebeuren, komt onder "Voor de ontwikkelaar".

## Elke versie nakijken
1. **Eén werkwijze:** doet een nieuw scherm hetzelfde als de andere (toetsen, klik, tips, bladeren, stoppen)?
2. **Hergebruik:** bestaat dit al ergens? Dan die code gebruiken of ze samen op één plaats zetten.
3. **Dood:** code die niemand nog oproept, gaat weg. Een test die niets meer bewaakt, ook.
4. **Echt gebruik:** speel wat een kind doet: een reeks met fouten, stoppen halverwege, morgen verder, een klein venster, een oude databank.

Na elke 3 versies komt een ronde die alleen nakijkt en opruimt.

## De rij
| | Voor | Wat | Waar |
|---|---|---|---|
| [x] | 🧒 | **V · 1.4.3** (#246) het venster minstens 120×30, de leerstof naast een vraag korter | [venstergrootte](afgewerkt/venstergrootte.md) |
| [x] | 🧒 | **1.5** lezen: nog 10 teksten voor het 5de, een tweede reeks vragen bij elke tekst, het juiste antwoord niet langer het langste (#242) | [leesteksten](afgewerkt/taal/leesteksten.md) |
| [x] | 🧒 | **1.6** badges en de trofeeënbalk | [motivatie](afgewerkt/motivatie.md) |
| [x] | 🌍 | **1.7** de demo zonder licentie, die niets bewaart; de snelgids, de veelgestelde vragen en de Bijbel | [licentie](licentie.md) |
| [x] | | **nakijkronde 1** · 1.7.1: dode en dubbele code weg, met een test die het bewaakt | |
| [x] | 🌍 | **1.8** Frans aanvullen: A1 en A2, de elf dunste onderwerpen (#226) | [aanvullen](afgewerkt/frans/aanvullen.md) |
| [x] | 🧒 | **1.9** de winkel: achtergronden en huisdieren | [motivatie](afgewerkt/motivatie.md) |
| [x] | 🧒 | **1.10** lange leesteksten van 5 à 6 pagina's | [leesteksten](afgewerkt/taal/leesteksten.md) |
| [x] | | **nakijkronde 2** · 1.10.1: kopieën in de code samen op één plaats, met een test die het bewaakt | |
| [x] | 🌍 | **1.11** Frans: korte teksten van 6 naar 15 (A3) | [aanvullen](afgewerkt/frans/aanvullen.md) |
| [x] | 🌍 | **1.12** 20 leesteksten voor het 6de, met reeks B | [leesteksten](afgewerkt/taal/leesteksten.md) |
| [x] | 🌍 | **1.13** 20 leesteksten voor het 4de, met reeks B | [leesteksten](afgewerkt/taal/leesteksten.md) |
| [x] | 🌍 | **1.14** Frans: de rest (A4), de markeerders met de muis (#179) | [aanvullen](afgewerkt/frans/aanvullen.md) |
| [x] | | **nakijkronde 3** (in 1.15.0): een databank van 1.4 speelt verder in 1.14, en geen nieuwe dode of dubbele code | |
| [x] | 🌍 | **1.15** schermen: een kader rond elk scherm zonder eigen vakken (#95) | |
| [x] | 🧒 | **1.16** Taal: scheidbare werkwoorden en het bijvoeglijk voltooid deelwoord (#157) | |
| [x] | 🌍 | **1.17** Frans: uit het geheugen schrijven en een tekst aanvullen (#168) | |
| [x] | 🧒 | **1.18** Taal: het taaldossier, een kort verhaal ontleden en in de verleden tijd zetten (#157) | |
| [x] | | Wiskunde, de extra's van het rasterveld (#128): waren al gebouwd in 0.54.0 | [wiskunde](wiskunde/README.md) |
| [x] | 🌍 | **1.19** de winkel dicht en de klasstand, voor scholen en coaches | [avatar-ouders](afgewerkt/avatar-ouders.md) |
| [x] | | **nakijkronde 4** (in 1.19.0): een databank van 1.4.1 speelt verder in 1.19, en het aanduiden van woorden zonder doorgeefregels | |
| [x] | 🧒 | **1.20** Breuken zien: de breukenmuur, balken snijden en waarom? (deel C) | [breuken](afgewerkt/wiskunde/breuken.md) |
| [x] | 🧒 | **1.21** Rekentaal: vóór en na bij getallen, drievoud tot tienvoud, "750 is de helft van …" | [rekentaal](afgewerkt/wiskunde/rekentaal.md) |
| [x] | 🌍 | **1.22** vaardigheidspunten, fase 1: meten uit de bewaarde antwoorden, alleen te zien met een hulpje voor de ontwikkelaar | [vaardigheidspunten](vaardigheidspunten.md) |
| [x] | | **nakijkronde 5** (tot 1.22.0): een databank van 1.4.1 speelt verder in 1.22, een test die soms door toeval faalde, en Snelrekenen blijft kaal | |
| [x] | 🧒 | **1.23** Zelf schrijven, gelezen door ouder/leraar (#144) | [zelf-schrijven](afgewerkt/taal/zelf-schrijven.md) |
| vóór 1.90 | 🧒 | Het avontuur: het eiland met de kaart en het dagboek, als het kan (de ontwikkelaar, 25/12); eerst de proef op papier, dan "actie" | [avontuur](avontuur.md) |
| 1.90 | 🌍 | Installeren op Windows en Linux: het installatieprogramma, de uitrolgids en de snelkoppeling (therif0/leeravontuur#340); eerst de test op een echte Windows-computer en de keuzes | [windows-scholen](windows-scholen.md) |

Een fout die het kind merkt, gaat altijd voor.

## Voor de ontwikkelaar
- **Vaardigheidspunten:** `python3 tools/vaardigheidspunten.py` op echte gegevens. Kloppen de getallen met wat je ziet? Dan kan fase 2.
- **Releases:** in het weekend `bash tools/uitgave.sh --alles` (Linux), in de week
  `powershell -ExecutionPolicy Bypass -File tools\uitgave.ps1 --alles` (Windows). Met `--proef` erbij zie je eerst wat er gebeurt.
- Nakijken wat alleen op een echte computer kan: `docs/testlijst.md`.
- **Windows voor scholen** (pas voor 1.90): de test in [windows-scholen](windows-scholen.md) op een echte Windows-computer, en de keuzes daar. Daarna "actie".
- De officiële Franse woordenlijst (Bijlage 1, #161): zonder die lijst blijven de woordthema's zoals ze zijn.
