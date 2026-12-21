# Een lokaal gebruikslog

**Status:** in overleg (de ontwikkelaar, 21/12/2026). Nog niet bouwen: wacht op de open vragen en op "actie".

## Waarom
De ontwikkelaar deelt het programma met een paar gezinnen. Hij wil weten of de kinderen het na de eerste dagen
**blijven gebruiken**, en **welke onderwerpen** ze openen.

## Gekozen (de ontwikkelaar, 21/12)
- Per sessie: de datum en het uur van de start, de duur, en de geopende onderwerpen.
- In een lokaal bestand, op de computer van het kind. Er gaat **nooit** iets over het internet.
- Geen namen of andere persoonlijke gegevens. Geen scores, geen juist of fout.
- Lukt het schrijven niet, dan werkt het programma gewoon verder en ziet het kind geen fout.
- Sluit het venster midden in een sessie, dan blijft bewaard wat er al gelogd was.
- Geen overzichtsscherm en geen nieuw menu-item (zie vraag 1).
- Geen nieuwe afhankelijkheden.

## Wat er al is (nagekeken in de code, 21/12)

### 1. Bewaart het programma al sessies?
Ja, in SQLite: `leeravontuur.db` in de datamap, via `kern/opslag.py`.

| Tabel | Wat erin staat | Bruikbaar voor het log? |
|---|---|---|
| `sessies` | het kind, de modus, de vaardigheid, het leerjaar, `start`, `einde` | deels: een "sessie" is hier **één reeks oefeningen**, niet één keer het programma gebruiken |
| `antwoorden` | elke vraag met het tijdstip, het antwoord, juist of fout | nee: precies wat niet in het log mag |
| `algemeen` | `laatste_oefening:<kind>` voor ▶ Verder | nee: alleen de laatste |

- **Goed nieuws:** op welke dagen een kind oefende en welke oefeningen het deed, staat er nu al in, ook voor de
  voorbije dagen.
- **Wat ontbreekt:** het programma openen zonder te oefenen, de leerstof bekijken, een onderwerp openen en bij "Hoe
  moeilijk?" teruggaan, en de duur van het hele gebruik.
- **Niet hergebruiken als logbestand**, om twee redenen:
  1. in de databank staan namen en antwoorden, dus een gezin kan ze niet zomaar doorgeven;
  2. mislukt een schrijfopdracht naar de databank, dan toont het hoofdmenu "Bewaren lukte niet". Dat mag hier niet.
- **Wel hergebruiken:** het patroon van `kern/foutlog.py` (een tekstbestand in de datamap, en schrijven geeft nooit
  een fout), `kern/paden.py` voor de plaats en `kern/klok.py` voor de tijd.

### 2. Waar beginnen en eindigen een sessie en een onderwerp?

| Wat | Begin | Einde |
|---|---|---|
| Sessie (een kind gebruikt het programma) | `App.start` (`terminal/app.py`): na de keuze bij "Wie ben jij?", bij `activeer(kind)` | als `hoofdmenu()` terugkeert (Stoppen of Esc) |
| Onderwerp uit een menu | `navigatie.start` (`terminal/navigatie.py`): oefenen, leerstof, 60 seconden … | als die functie terugkeert |
| Onderwerp langs een andere weg | ▶ Verder, Herhalen, Gemengd oefenen, de instaptoets en Leerstof in het hoofdmenu gaan **niet** langs `navigatie.start` | elk zijn eigen functie |

- **Het venster sluiten:** er is geen code die dat opvangt, dus een regel "einde" komt er dan niet. Getest met een hard
  afgebroken proces op Linux: het antwoord was bewaard, `einde` bleef leeg. Het log mag dus nooit rekenen op een nette
  afsluiting.

### 3. Werkt de plaats nog als het één Windows-`.exe` wordt?
Ja, volgens de code. Het log komt in dezelfde datamap als de databank:
- Windows: `%APPDATA%\Leeravontuur` · Linux: `~/.local/share/leeravontuur`.
- Die map hangt niet af van waar het programma staat. Een `.exe` in één bestand pakt zich bij elke start uit in een
  tijdelijke map; alleen de inhoud (JSON) komt daarvandaan, de gegevens niet.
- Er is al een Windows-uitgave (een map met `Leeravontuur.exe`, PyInstaller `--onedir`) met dezelfde datamap.
- **Nog niet getest:** één bestand (`--onefile`) is nooit gebouwd, en de controle van de uitgave kijkt niet of er in de
  datamap geschreven wordt. Dat hoort in fase 2.
- **Let op:** Python uit de Microsoft Store kan `%APPDATA%` omleiden naar een eigen map. Wie daarna naar de `.exe`
  overstapt, kan dan een lege datamap zien. Dat geldt ook voor de databank, niet alleen voor het log.

## Voorstel: het bestand
`gebruikslog.jsonl` in de datamap: één regel JSON per gebeurtenis, en er komt alleen bij.

```
{"tijd": "2026-12-22T16:30:05+01:00", "wat": "start", "v": 1}
{"tijd": "2026-12-22T16:30:41+01:00", "wat": "onderwerp", "id": "wiskunde.breuken.herkennen"}
{"tijd": "2026-12-22T16:31:44+01:00", "wat": "bezig"}
{"tijd": "2026-12-22T16:42:10+01:00", "wat": "onderwerp", "id": "taal.zinsontleding.zinsdelen"}
{"tijd": "2026-12-22T16:49:58+01:00", "wat": "einde"}
```

- **start** en **einde:** het begin en het nette einde van een sessie. `v` is de versie van het formaat.
- **onderwerp:** het id uit het leerplan. Die ids worden nooit hernoemd.
- **bezig:** hoogstens één keer per minuut, en alleen als het kind iets typt of klikt. Zo is de duur ook bekend als
  het venster zomaar sluit: het verlies is ongeveer één minuut.
- **De duur** staat niet als getal in het bestand: het is de tijd van `start` tot `einde`, of tot de laatste regel.
- **Waarom regels en geen gewoon JSON-bestand:** elke regel wordt meteen weggeschreven en het bestand wordt nooit
  herschreven. Breekt de laatste regel halverwege af, dan blijven alle andere leesbaar.
- **Klein:** ongeveer 3 kB per uur (een schatting).
- **Niet gelogd:** het deel ouder/leraar en de demokinderen.

Waarom een eigen bestand mag naast gouden regel 4 ("alleen via `kern/opslag.py`"): het zijn geen gegevens waar het
programma op steunt, net als `fouten.log`. Het programma schrijft het log, maar leest het nooit.

## Open vragen
1. **Een halve zin in de opdracht:** er stond "overview screen or new menu item." zonder begin. Ik las dat als **geen**
   overzichtsscherm en **geen** nieuw menu-item. Klopt dat?
2. **Hoe krijg jij het bestand?** De map is verborgen in Windows en het programma verstuurt niets.
   *Aanbeveling:* een korte uitleg voor de ouder (Windows-toets + R, `%APPDATA%\Leeravontuur`, het bestand zelf
   mailen). Dat vraagt geen code. Anders: het log ook in Documenten/Leeravontuur zetten, waar een ouder het makkelijk
   vindt, maar een kind ook.
3. **Meer kinderen op één computer:** zonder onderscheid lijken twee kinderen die elk één keer komen op één kind dat
   terugkomt. *Aanbeveling:* een volgnummer per kind (`"kind": 1`), zonder naam. Dan wist "Alles van dit kind wissen"
   ook zijn regels in het log.
4. **Wat is een sessie?** *Aanbeveling:* van het kiezen van een kind tot Stoppen, een ander kind of het sluiten. Het
   programma openen zonder een kind te kiezen, telt dan niet.
5. **Een pauze:** het kind laat het programma openstaan en gaat eten. *Aanbeveling:* een stilte van meer dan 5 minuten
   niet meetellen in de duur. Dat gebeurt bij het lezen; het bestand verandert er niet door.
6. **Wat telt als een geopend onderwerp?** *Aanbeveling:* elk onderwerp dat het kind kiest, ook als het alleen de
   leerstof bekijkt of bij "Hoe moeilijk?" teruggaat. Herhalen, Gemengd oefenen en de instaptoets krijgen een eigen id
   (`herhalen`, `gemengd`, `instaptoets`), want daar kiest het kind geen onderwerp.
7. **Voor wie staat het aan?** Voor iedereen, of alleen bij de testgezinnen? *Aanbeveling:* voor iedereen, met een zin
   in de README bij "Gegevens en privacy". Vertel het de gezinnen vooraf, en vraag de ouder of die het bestand wil
   delen: ook zonder naam weet jij van welk gezin het komt.
8. **De dagen van vóór het log:** wil je de oude reeksen uit de databank één keer overnemen (alleen de start, de duur en
   het onderwerp)? *Aanbeveling:* nee, tenzij de gezinnen al bezig zijn; dan mis je anders net de eerste dagen.

## Fasen (pas na "actie")
| Fase | Wat |
|---|---|
| 1 | `kern/gebruikslog.py`: een regel toevoegen, nooit een fout geven. Tests: een map waar niet geschreven kan worden, een volle schijf, een afgebroken laatste regel, geen naam of score in het bestand |
| 2 | De koppeling in `App.start`, `navigatie.start`, ▶ Verder, Herhalen, Gemengd, de instaptoets en Leerstof; `bezig` bij een toets of klik. Tests: elke weg geeft één regel, en een hard afgebroken proces behoudt het log. Nakijken in de Windows-`.exe` |
| 3 | De README (privacy), de uitleg voor de ouder om het bestand te vinden, de CHANGELOG |
