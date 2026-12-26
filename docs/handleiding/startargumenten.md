# Startargumenten

[← terug naar de inhoud](README.md)

Je start het programma met `python3 leeravontuur.py` (op Windows `python leeravontuur.py`). Achter de opdracht kun je
een of meer **argumenten** zetten, bv.:

```text
python3 leeravontuur.py --kleurenblind
python3 leeravontuur.py --kleurenblind blauw-geel --geen-muis
python3 leeravontuur.py --ouder
python3 leeravontuur.py --help
```

`--help` toont deze lijst ook in de terminal.

## Alle argumenten

<!-- auto:argumenten -->
| Argument | Wat het doet |
|---|---|
| `--kleurenblind [rood-groen of blauw-geel]` | kleuren voor kleurenblindheid (standaard: rood-groen) |
| `--contrast` | hoog contrast (zwart-wit) |
| `--geen-kleur` | geen kleuren gebruiken |
| `--ascii` | alleen eenvoudige tekens (voor oude terminals) |
| `--venster [120x30 of 120x40]` | zo groot start het venster, als de terminal luistert |
| `--geen-muis` | muis uitzetten (tekst selecteren werkt dan gewoon) |
| `--zonder-klokvenster` | de wijzerklok in de terminal tekenen, niet in een eigen venster |
| `--ouder` | meteen naar het deel ouder/leraar (rapporten, kinderen, Stoppen op slot openen) |
| `--toets` | de toetsen, los van het oefenen: een toets maken met een ID, of als ouder of leraar toetsen klaarzetten |
| `--toetsid` | meteen de toets met dit ID openen (bv. K7M4P) |
| `--demo` | de demo: alles is open en er wordt niets bewaard (met een demokind of een democlas om te tonen) |
| `--wachtwoord-vergeten` | het wachtwoord van ouder/leraar ontgrendelen met een code van Solve It Now |
| `--wachtwoord-wissen` | ==SUPPRESS== |
| `--licentie` | een licentiesleutel uit dit bestand invoeren en tonen of ze geldig is |
| `--snelkoppeling` | snelkoppelingen in het menu maken: Zevenmijl en Zevenmijl Toetsen (Linux) |
| `--startvenster` | ==SUPPRESS== |
| `--fouten` | de laatste fouten uit het foutenlogboek tonen |
| `--debug` | bij een fout meteen stoppen met de volledige melding |
| `--test` | de automatische tests uitvoeren |
| `--versie` | versie tonen |
<!-- /auto -->

## Toetsen: `--toets` en `--toetsid`

`--toets` opent **Zevenmijl Toetsen**, los van het oefenen. Dat doet ook een dubbelklik op `zevenmijl-toetsen-win.bat` (Windows) of
`zevenmijl-toetsen-linux.sh` (Linux). Het kind typt het ID van zijn toets; de ouder of leraar typt zijn wachtwoord en maakt een toets. Met
`--toetsid K7M4P` staat het kind meteen bij die toets.

- **Weinig tijd?** Kies bij *Waarover gaat de toets?* voor *Automatisch*: je geeft een vak en een duur, het programma kiest de onderwerpen uit wat het kind
  oefende. Alles blijft te veranderen.
- **De resultaten** staan bij *Voor ouder of leraar* › *Resultaten*, en ook bij *Ouder/leraar* › *Rapporten* › *Toetsen*. Het kind ziet zijn resultaat pas als je
  het vrijgeeft, tenzij je bij het maken van de toets iets anders koos.
- **Delen met een collega:** *Mijn toetsen* › je toets › *Delen* geeft een deelcode of een toetsbestand. Je collega opent ze met *Toets openen*. Wie de code
  heeft, heeft de antwoorden: kinderen krijgen alleen het ID.
- **Op papier:** *Mijn toetsen* › je toets › *Afdrukken* maakt de toets, de verbetersleutel of allebei op A4. Het zijn dezelfde vragen, nummers en punten als op het
  scherm, dus een klas kan half op papier en half op de computer werken. De sleutel toont alle antwoorden: wis het bestand als kinderen deze computer gebruiken.
  Wie naast elkaar zit, geef je variant B: *Nieuwe toets hiervan* › *Variant B*. Het [logo van de school](ouderdeel.md#afdrukken) komt er vanzelf op.
- **In een klas met meer computers:** gebruik een *toetsmap*, een gedeelde map van de school of een USB-stick.
  1. Stel ze op elke computer één keer in: *Voor ouder of leraar* › *De toetsmap*. ICT kan dat ook met `LEERAVONTUUR_TOETSMAP`.
  2. Elke toets die je maakt, komt vanzelf in de map. Een kind opent ze met het ID op elke computer met die map. Ze start met het wachtwoord van ouder/leraar daar.
  3. Liever één wachtwoord voor alle computers? *Mijn toetsen* › je toets › *Voor een klas*: kies een toetswachtwoord. Daarmee start, pauzeer en hervat je de toets
     op elke computer.
  4. Een kind zonder account op zijn computer typt zijn voornaam en klasnummer.
  5. *Resultaten* toont iedereen in één lijst. Wat je vrijgeeft, haalt de computer van het kind bij de volgende start op.
  - De map is ook een reservekopie van je toetsen: *Toets openen* › *Een kopie uit de toetsmap* haalt een toets terug op een nieuwe computer, of als je ze wiste.
  - Valt het netwerk weg, dan gaat er niets verloren: het programma probeert het later opnieuw.
  - De bestanden zijn onleesbaar voor wie ze gewoon opent, maar het is geen kluis. Laat ICT de rechten van de map instellen, en ruim ze na de toets op:
    alles wat bij het ID hoort, mag weg als de resultaten opgehaald en teruggestuurd zijn.
- **Pauze tijdens een toets:** `F9`, en dan het wachtwoord van ouder of leraar. Die toets staat niet op het scherm.
- **Wat het programma niet kan:** een ander venster of de browser blokkeren. Tijdens een toets houdt de ouder of leraar dat zelf in het oog.

## Weergave: voor één keer

`--kleurenblind`, `--contrast`, `--geen-kleur`, `--ascii`, `--geen-muis` en `--zonder-klokvenster` gelden **alleen
voor die keer** en worden niet bewaard. Wil je het altijd zo, laat de ouder het dan per kind instellen bij
[Weergave](opties.md) (de kleuren kiest het kind bij Mijn avatar). Zo kan een ouder bv. even in hoog contrast kijken
zonder de instellingen van het kind te veranderen. Hoe elk thema eruitziet: [Weergave → De thema's naast
elkaar](opties.md#de-themas-naast-elkaar).

- `--kleurenblind` zonder meer = rood-groen; `--kleurenblind blauw-geel` voor blauw-geel.
- `--ascii` is voor oude terminals (bv. een oud Windows-venster) die lijnen of symbolen als vreemde tekens tonen.
- `--venster 120x40` (of `120x30`): zo groot wordt het venster, als de terminal luistert. Het startvenster gebruikt dit.
- `--geen-muis`: als klikken problemen geeft, of als je tekst wil selecteren en kopiëren.
- `--zonder-klokvenster`: de wijzerklok gewoon in de terminal, zonder het [klokvenster](wiskunde/tijd-geld-snelheid.md#het-klokvenster)
  (bv. via ssh, of als het venster op jouw computer niet goed werkt).

![--ascii](beelden/start-ascii.svg)

## Opdrachten die meteen stoppen

Deze doen één ding in de terminal en starten het programma niet:

| Argument | Wat je ziet |
|---|---|
| `--versie` | bv. `Zevenmijl 1.52.0 · een leerprogramma van Solve It Now · alle rechten voorbehouden · zevenmijl.be` |
| `--licentie BESTAND` | De licentiesleutel uit dat bestand wordt ingevoerd; je ziet of ze geldig is en tot wanneer (zie [werk/licentie.md](../../werk/licentie.md)). |
| `--test` | Alle automatische tests lopen (een paar honderd); op het einde `OK` of wat er misliep. |
| `--fouten` | De laatste 3 meldingen uit het foutenlogboek, en waar het bestand staat. Zie [Problemen oplossen](problemen-oplossen.md#het-foutenlogboek). |
| `--wachtwoord-vergeten` | Toont een vraagcode (`HV-…`) om naar Solve It Now te sturen en vraagt de ontgrendelcode (`HO1-…`) die je terugkrijgt; klopt ze, dan is het wachtwoord van ouder/leraar gewist (de gegevens blijven). |
| `--snelkoppeling` | Linux: maakt "Zevenmijl" en "Zevenmijl Toetsen" in het startmenu (bij Onderwijs/Education), met de laars als icoon. |

`--demo` start de demo: alles is open en er wordt niets bewaard. Je kiest een demokind (Mila, 5de leerjaar, ± 3 weken geoefend), een
democlas (5 kinderen) of leeg beginnen. Je eigen gegevens blijven ongemoeid; exporteren kan in de demo niet.

`--ouder` start wel het programma, maar gaat meteen naar het wachtwoord van het [ouder/leraar](ouderdeel.md). Zo
opent de ouder ook Stoppen op slot (Ouder/leraar › Kinderen › kind › Stoppen op slot), ook als de pin van ouder/leraar vergeten is:

![--ouder](beelden/start-ouder.svg)

`--debug` zet het vangnet uit: bij een fout stopt het programma met de volledige foutmelding in plaats van "Oei, er
ging iets mis". Alleen nodig om een fout te zoeken.

`--_klokvenster` is **intern**: alleen de Windows-uitgave (`zevenmijl-terminal.exe`) gebruikt het om het
[klokvenster](wiskunde/tijd-geld-snelheid.md#het-klokvenster) als eigen proces te starten. Zelf heb je het nooit nodig.

## Omgevingsvariabelen (voor gevorderden)

| Variabele | Wat het doet |
|---|---|
| `LEERAVONTUUR_DATA` | Een andere map voor de gegevens (de databank, reservekopieën, het foutenlogboek, `feedback.txt`). Bv. om op een USB-stick te werken of om iets uit te proberen zonder de echte gegevens. |
| `LEERAVONTUUR_DOCUMENTEN` | Een andere map voor geëxporteerde rapporten. |
| `LEERAVONTUUR_TOETSMAP` | De toetsmap van de klas, ingesteld door ICT. Gaat voor op wat de leraar koos. |
| `LEERAVONTUUR_DEBUG=1` | Hetzelfde als `--debug`. |
| `LEERAVONTUUR_BIJWERKEN=nee` | Het startbestand haalt geen nieuwe versie op (alleen van belang in een kopie van git). |
| `LEERAVONTUUR_ZAAD` | Altijd dezelfde vragen (gebruikt voor de schermafdrukken van deze handleiding). |
| `LEERAVONTUUR_AAP`, `LEERAVONTUUR_AAP_SEEDS`, `LEERAVONTUUR_AAP_RONDES` | Voor de automatische "aapjestest": hoe lang die willekeurig op toetsen drukt. |

Voorbeeld (Linux): `LEERAVONTUUR_DATA=~/proef python3 leeravontuur.py`. Op Windows (PowerShell):
`$env:LEERAVONTUUR_DATA="C:\proef"; python leeravontuur.py`.
