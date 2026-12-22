# Een lokaal gebruikslog

**Status:** afgewerkt: gebouwd in 1.0.10 ("actie", de ontwikkelaar, 22/12/2026).

## Waarom
De ontwikkelaar deelt het programma met een paar gezinnen. Hij wil weten of de kinderen het na de eerste dagen
**blijven gebruiken**, en **welke onderwerpen** ze openen.

## Gekozen (de ontwikkelaar, 21/12)
- Per sessie: de datum en het uur van de start, de duur, en de geopende onderwerpen.
- In een lokaal bestand, op de computer van het kind. Er gaat **nooit** iets over het internet.
- Geen namen of andere persoonlijke gegevens. Geen scores, geen juist of fout.
- Lukt het schrijven niet, dan werkt het programma gewoon verder en ziet het kind geen fout.
- Sluit het venster midden in een sessie, dan blijft bewaard wat er al gelogd was.
- Geen nieuw menu-item. Wel een **scherm** voor ouder/leraar, in Rapporten (22/12).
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

## Het bestand
`gebruikslog.jsonl` in de datamap: één regel JSON per gebeurtenis, en er komt alleen bij.

```
{"tijd": "2026-12-22T16:30:05+01:00", "kind": "<willekeurig id>", "wat": "start", "v": 1}
{"tijd": "2026-12-22T16:30:41+01:00", "kind": "<willekeurig id>", "wat": "onderwerp", "id": "wiskunde.breuken.herkennen"}
{"tijd": "2026-12-22T16:31:44+01:00", "kind": "<willekeurig id>", "wat": "bezig"}
{"tijd": "2026-12-22T16:49:58+01:00", "kind": "<willekeurig id>", "wat": "einde"}
```

- **bezig:** hoogstens één keer per minuut, en alleen als het kind iets typt of klikt. Sluit het venster zomaar, dan is
  het verlies ongeveer één minuut.
- **De duur** staat niet in het bestand; het programma rekent ze uit bij het lezen.
- Elke regel wordt meteen weggeschreven. Breekt de laatste regel halverwege af, dan blijven alle andere leesbaar.
- Een eigen bestand mag naast gouden regel 4 ("alleen via `kern/opslag.py`"): het programma steunt er niet op, net als
  bij `fouten.log`.

## De keuzes bij de open vragen (de ontwikkelaar, 22/12)
1. **Een scherm:** ja, in **Rapporten** (toets G in het rapport van een kind): het gebruik in de laatste 30 dagen.
2. **Het bestand bezorgen:** de ouder mailt het zelf. Met **B** in dat scherm komt er een kopie in
   Documenten/Leeravontuur, zodat niemand een verborgen map moet zoeken.
3. **Kinderen uit elkaar houden:** alleen het willekeurige id dat elk kind al heeft. De naam staat enkel op het scherm.
4. **Een sessie:** van het kiezen van een kind tot Stoppen, een ander kind of het sluiten.
5. **Een pauze:** een stilte van meer dan 5 minuten telt niet mee.
6. **Een geopend onderwerp:** elke keuze, ook alleen de leerstof of terug bij "Hoe moeilijk?". Herhalen, Gemengd oefenen
   en de instaptoets hebben een eigen id.
7. **Aan voor iedereen**, met uitleg in de README.
8. **Geen oude reeksen** overnemen.

## Gebouwd (1.0.10)
- `kern/gebruikslog.py`; de koppeling in `App.start`, `Scherm.toets`, `navigatie.start`, ▶ Verder, Herhalen, Gemengd,
  de instaptoets en Leerstof; het scherm in `schermen/ouder.py`; `tests/test_gebruikslog.py`.
- Demokinderen en het deel ouder/leraar worden niet gelogd. "Alles van dit kind wissen" wist ook zijn regels.
- **Nog door de ontwikkelaar na te kijken:** het sluiten met het kruisje in de Windows-`.exe` (`docs/testlijst.md`).
