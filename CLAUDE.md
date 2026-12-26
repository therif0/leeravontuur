# Zevenmijl: afspraken voor wie aan deze code werkt

Leerprogramma van **Solve It Now** voor kinderen in Vlaanderen ("Jij en de leerstof, zonder afleiding. Elke oefening
een stap verder in je leeravontuur."). Alle rechten voorbehouden, zie `LICENSE`.
Alle teksten in het programma zijn Nederlands (Vlaams), met komma als decimaalteken.

**Doel:** 2 doelen, even belangrijk, om beurten: het testkind (5de leerjaar: wat hij dit jaar nodig heeft, en niets
vergeten) en het product (ook voor andere Vlaamse kinderen, scholen en coaches).

## Architectuur (niet doorbreken)
Elke laag kent alleen de lagen eronder:
```
terminal/curriculum/  leerplan: Vak › Domein › Onderwerp = de menu's (wijst naar kern-ids en schermen)
terminal/             weergave en invoer (curses): schermen, Oefenaar, navigatie, thema, tekens
venster/              tkinter-vensters, elk in een eigen proces (klokvenster, startvenster op Linux)
startvenster/         het venster dat Zevenmijl start op Windows (C#); leest alleen inhoud/startvenster.json (Linux: venster/startvenster.py)
papier/               een blad op A4 als HTML (Ouder/leraar › Afdrukken); kent alleen de kern
kern/                 alle logica en opslag: onderwerpen, nakijken, diagnose, klad, punten, rapporten (geen curses)
inhoud/               data: leerlijnen per vaardigheid, vraagstukwerelden, avatar (JSON)
```
Gouden regels:
1. Logica in de kern, nooit in een scherm; de kern kent geen curses, kleuren of menu's.
2. Wat het kind ziet, komt uit data of de registry (leerlijnen, `curriculum/`), niet uit losse code per scherm.
3. Eén codepad: toets en klik doen hetzelfde; elke oefening gebruikt dezelfde werkwijze (lees, klad, antwoord).
4. Bewaarde gegevens zijn heilig: alleen via `kern/opslag.py`, antwoorden alleen toevoegen, ids nooit hernoemen,
   schema alleen via een nieuwe migratie.
5. Een kind ziet nooit een crash of verloren werk; elke nieuwe regel krijgt een test die haar bewaakt.

## Altijd (details in `docs/architectuur.md`)
- De kern importeert nooit curses; teksten uit de kern hebben een *rol*, geen kleur. Kleuren alleen via de rollen van
  `terminal/thema.py`; juist/fout altijd ook met een symbool (✔ ✘ !).
- Elk klikbaar element krijgt een klikzone met dezelfde actie als de toets. Alles past in 120×30 (het minimum) en groeit mee tot
  120×40 (`terminal/indeling.py`). Nieuwe speciale tekens in `terminal/tekens.py`. Een getypt teken via
  `scherm.teken_van(k)`, nooit `chr(k)`.
- Exact rekenen met `Decimal`/`Fraction`. Tijd via `kern/klok.py`. Opslag alleen via `kern/opslag.py`; elke oefening
  via een `Sessie`.
- Elke oefening: lees, klad (Tab), antwoord; F1 = tips (niet `?`), dan de spiekbrief; fout = één tweede kans.
- Een nieuw onderwerp = een `Onderwerp`-subklasse + leerlijn-JSON + `kern/catalogus.py` + een regel in
  `terminal/curriculum/`.

## Waar staat wat
- `docs/architectuur.md`: lagen (kern, venster/klokvenster, papier, terminal) · gegevens, opslag en stabiliteit · de vaste
  werkwijze (klad, tips, tweede kans, spiekbrief, stoppen) · nieuwe onderwerpen en soorten invoer · vraagstukken ·
  punten, wachtwoorden, rapporten en het slot · Gemengd oefenen · Taal · Werkwoordspelling · Menu's.
- `werk/licentie.md`: licentiesleutels en de demo.
- `docs/website.md`: wat er op de website moet veranderen, en de prompt voor Claude Design.

## Menu's
Alle menu's komen uit het leerplan `terminal/curriculum/` (`Vak` › `Domein` › `Onderwerp`). Bewaarde ids nooit
hernoemen; hoogstens 10 items per menu.

## Platformen
Windows en Linux, Python 3.10+. Alleen de standaardbibliotheek; op Windows `windows-curses` (requirements.txt).
Starten: `leeravontuur.py` (kijkt de Python-versie en curses na, dan `leeravontuur/__main__.py`), met een
dubbelklikbestand per systeem: `zevenmijl-win.bat`, `zevenmijl-linux.sh` (`.gitattributes` bewaakt CRLF/LF).
`oefeningen.py` is de oude naam en start `leeravontuur.py`.

## Testen
- `python3 -m unittest discover -s tests` (of `python3 leeravontuur.py --test`). Draait ook in CI op Linux en Windows,
  zoveel als nodig is (`tests/ci_niveau.py`: Geen, Documenten, Normaal, Maximum; `docs/architectuur.md`, CI).
- Schermen testen zonder terminal met `terminal/nepscherm.py` (toetsen, ("klik_op", actie), ("wiel", ±1)). Klik via
  de zone van een actie, niet via ("klik", y, x), zodat een test juist blijft als een vak verschuift.
- Echte terminaltest: tmux 120×30, gestart met `TERM=xterm-256color` (anders leest ncurses muiscodes als Esc + tekens).
  Muisklik met SGR-codes: `tmux send-keys -t <sessie> -l $'\e[<0;X;YM'` (X en Y vanaf 1), daarna altijd de
  loslaatcode `$'\e[<0;X;Ym'`, anders telt de volgende klik niet. X10-codes (`\e[M` + 3 bytes) werken niet.

## Werkwijze met Claude
- **De ontwikkelaar beslist** over alles wat het kind of de ouder ziet: menu's, namen, volgorde, teksten, rapport, export.
  Claude doet een voorstel met een aanbeveling en bouwt pas na zijn akkoord. Noem hem "de ontwikkelaar", geen namen.
- **Eerst een werkbestand.** Elke nieuwe functie of update wordt eerst uitgedacht in een md-bestand in `werk/`
  (vragen, keuzes, fasen; zie `werk/README.md`). Er wordt pas gebouwd als de ontwikkelaar "actie" zegt. Het werkbestand is
  het plan en bevat alleen de huidige taak.
- **Grote verandering** (een verbouwing, een nieuw vak): eerst een afvinkbare inventaris van wat er nu is, dan een
  plan in fasen. Elke fase: eigen commit(s), tests groen, dan stoppen en melden: wat veranderde, afwijkingen van het
  plan, de testoutput en de volgende fase. Pas verder na akkoord.
- **Meerdere versies tegelijk:** keurt de ontwikkelaar een voorstel voor meerdere versies goed, dan bouwt Claude ze na
  elkaar zonder stop per fase. Elke versie op een eigen branch (gestapeld op de vorige), met een pull request naar
  `main`, hetzelfde bewijs en een kort bericht. Kleine keuzes die het voorstel niet noemt, neemt Claude zelf en zet
  ze onder "Keuzes" in de pull request. Claude stopt toch bij een databankmigratie, een wijziging aan het hoofdmenu,
  iets dat ingaat tegen een eerdere keuze van de ontwikkelaar, of een test die niet netjes op te lossen is. Op het
  afgesproken stoppunt volgt een volledig verslag.
- **Bewijs vóór "klaar":** de volledige suite (bij grote wijzigingen ook de lange aapjestest), schermen echt bekeken
  in tmux 120×30, en bij een verbouwing een vergelijking met de vorige versie op een kopie van echte gegevens. Wat niet
  nagekeken is, heet niet "klaar".
- **Geen suite voor alleen documenten** (de ontwikkelaar, 7/12): md-bestanden verplaatsen of hernoemen (en de links
  aanpassen) vraagt geen testsuite. Wel als het Python raakt: een py-bestand verplaatsen, een import of code.
- **Na een compact of pauze:** eerst het werkbestand met **Status: in aanbouw** in `werk/` lezen (het blok
  **Hervatten** en de regel **Nu**) en daar verdergaan.
- **Zuinig met tokens:** korte plannen en verslagen, testoutput alleen de laatste regels. CLAUDE.md blijft kort;
  details horen in `docs/architectuur.md`.
- **Buiten de opdracht:** de opdracht niet zelf uitbreiden. Een fout die **blokkeert** (een crash, verkeerd
  nakijken, een onbruikbaar scherm): meteen oplossen in de lopende branch en melden. Een fout die **niet blokkeert**:
  meteen een GitHub-issue (via `gh api repos/…/issues`), kort beschreven zodat ze makkelijk op te lossen is (de
  ontwikkelaar, 9/12).
- De ontwikkelaar test op een kopie van de gegevens (`LEERAVONTUUR_DATA`), met een testlijst.
- **Taal:** het programma en de documenten in de repo zijn in het Vlaams-Nederlands. Claude antwoordt de ontwikkelaar altijd
  in het Engels, ook als hij Nederlands schrijft.

## Uitbrengen
- `main` is de versie die het kind gebruikt. Er wordt nooit rechtstreeks op `main` gewerkt en de geschiedenis van
  `main` wordt nooit herschreven.
- Elke fase of verbetering op een eigen branch vanaf `main` (bv. `fase-13-werkwoorden`), met een pull request.
- Vóór je een pull request opent die een `.py`-bestand verandert: voer `docs/pr-loop.md` echt uit (de zoekopdrachten draaien, hun uitkomst in de pull request).
- Claude doet het releasebeheer: samenvoegen in `main` zodra *CI klaar* groen is en de ontwikkelaar akkoord geeft (merge-commit,
  geen squash).
- Elke versie: `VERSIE` in `leeravontuur/__init__.py`, een stukje in `CHANGELOG.md` in gewone taal, README bijwerken.
- Een release alleen bij een hoofd- of tussenversie (`X.0.0`, `X.Y.0`), niet bij een herstelversie (`1.3.1`). De ontwikkelaar start daarvoor
  `tools/uitgave.sh` (Linux) of `tools/uitgave.ps1` (Windows): dat zet de ontbrekende tags op `main` en ruimt met `--alles` de oude
  branches op, na een blik op mislukte releases. Elke tussenversie krijgt haar tag,
  maar van een reeks wordt alleen de laatste getest en uitgebracht (de ontwikkelaar, 23/12): GitHub bouwt dan zelf de zip en de release, met de
  herstelversies en de titels van de versies sinds de vorige release erbij.
- De handleiding (`docs/handleiding/`) wordt niet per versie herschreven, maar in één handleidingproject (een
  volledige test van alle functies + de handleiding voor kind, ouder en coach), als de ontwikkelaar dat vraagt. Tot dan:
  - een nieuw onderwerp komt in `NOG_TE_BESCHRIJVEN` in `tests/test_handleiding.py`;
  - een nieuw startargument komt meteen in `startargumenten.md`;
  - de automatische stukken bijwerken met `python3 docs/tools/handleiding.py`; `tests/test_handleiding.py` wordt rood
    als iets ontbreekt;
  - de schermafdrukken (`python3 docs/tools/schermafdrukken.py [naam…]`, tmux nodig, beelden in
    `docs/tools/scenarios.py`) tonen het voorbeeldkind Mila; bij een nieuw scherm alleen die beelden opnieuw maken.
- **De website volgt de release** (de ontwikkelaar, 25/12; details in `docs/website.md`). Claude Design bouwt ze, niet Claude Code:
  - verandert een versie iets dat ook op de website staat (onderwerpen, schermen, starten, licentie, hulp, naam), zet het dan in dezelfde
    pull request in `docs/website.md` onder *Nog op de website*;
  - bij elke release krijgt de ontwikkelaar, zonder dat hij het vraagt, de prompt voor Claude Design in één blok;
  - de website draagt het nummer van de release: `zevenmijl-site-X.Y.0.zip`, met hetzelfde nummer in `versie.txt`. Alleen de website verbeterd: `X.Y.0-2`.
- Na een nieuwe versie doorloopt de ontwikkelaar `docs/testlijst.md`; opmerkingen van het kind staan in `feedback.txt`
  (ouderdeel › Opmerkingen).

## Plan
- `docs/koers.md`: het doel, de vaste datum (de schooldemo, op 9/12 6 maanden opgeschoven naar rond half augustus
  2027), de periodes en de regel voor nieuwe ideeën (een fout die het kind merkt: meteen; past in de periode: in de
  rij; de rest: geparkeerd als GitHub-issue).
- `docs/plan.md`: de details en alle fasen. `werk/wiskunde/README.md`: de kaart van Wiskunde L3–L6 tot de demo.
- `werk/taal/README.md`: de kaart van Taal L3–L6 (T1–T11). `werk/afgewerkt/frans/README.md`: de kaart van Frans
  (F1–F9). `docs/taal.md`: het plan voor Taal (de keuzes van de ontwikkelaar, de domeinen, de kleuren per zinsdeel en
  woordsoort).