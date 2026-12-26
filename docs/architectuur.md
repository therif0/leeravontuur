# Architectuur in detail

De details bij `CLAUDE.md` (daar staan de lagen, de gouden regels en de werkwijze). Lees het stuk over het deel
waaraan je werkt. Uit CLAUDE.md gehaald op 16/11/2026, woord voor woord, zodat CLAUDE.md kort blijft.

## Lagen
- `leeravontuur/kern/` = alle logica: vragen maken, nakijken, diagnose, uitleg, leerlijnen, instellingen.
  **De kern importeert nooit curses** en weet niets van kleuren. Later moet er een GUI bovenop kunnen.
  Teksten die de kern teruggeeft hebben een *rol* ("accent", "dim", "goed" …), geen kleur.
- `leeravontuur/venster/` = vensters met tkinter, elk in een **eigen proces** (nu het klokvenster): `klokbeeld.py`
  maakt de klok als vormen (data; ook het SVG-beeld voor de handleiding), `klokvenster.py` tekent ze. De terminal
  start het via `terminal/venster.Klokvenster` en praat met JSON-regels; toetsen en klikken in het venster komen in
  `Scherm.toets` binnen alsof ze in de terminal gebeurden. Lukt het niet (geen tkinter of beeldscherm), dan tekent de
  terminal de klok. Het venster mag nooit in de weg zitten: bovenop zolang er een klok in beeld is, geen focus
  (Windows WS_EX_NOACTIVATE, X11 focusmodel active), plek via `klokvenster.kies_plek` (naast de terminal of
  rechtsboven, hoogstens een kwart breed; de Oefenaar houdt de tekst dan links van `LINKS`), versleepte plek bewaard
  (`klokvenster_plek` in de databank); F2 = de klok in de terminal. Tests gebruiken `NepKlokvenster`;
  `LEERAVONTUUR_KLOKVENSTER=0` zet het uit (schermafdrukken).
- `startvenster/` = het venster dat het programma op Windows start (C#, 1.67.0; `startvenster/README.md`). Het kent alleen `inhoud/startvenster.json` en de argumenten van
  het programma. Elke uitgave wordt gebouwd zonder docstrings (`--optimize 2`; `tools/windows_bundle_smoke.py` kijkt het na).
- `venster/startvenster.py` = hetzelfde venster op Linux (tkinter, 1.73.0), met `kern/startkeuze.py` en `venster/linux.py`; wat wat doet, staat in `startvenster/README.md`.
- `leeravontuur/papier/` = een blad om af te drukken (1.40.0; `werk/afdrukken.md`). Kent alleen de kern, geen curses (een test bewaakt dit). `pagina.html(blad)`
  maakt HTML voor A4 zonder internet; alle tekst gaat door `_t()` (veilig, lijnen, breuken). `openen.py` bewaart het bestand en opent de browser.
  - `kern/blad.py` kiest de vragen: `maak(Keuze)` is altijd hetzelfde bij dezelfde keuze. **De code** bevat die keuze, het startgetal, 3 letters per bron (uit de
    vaste id) en 2 controleletters over de vragen zelf. Bij elk gemaakt blad bewaart `onthoud` enkel de code (`blad:<code>` in `algemeen`, 1.44.0), voor de lijst bij *Een blad opnieuw*. Maakt een nieuwe versie andere vragen, dan zegt `van_code` dat.
  - `kern/bladvorm.py` zegt per vraag hoe ze op papier staat (`Vorm`), of None als dat (nog) niet kan. **Een nieuwe soort invoer** beslis je daar;
    `tests/test_afdrukken.py` wordt rood als dat vergeten is.
  - **Een tekening** (1.41.0): `Vorm.extra["tekening"]` is een model uit `kern/modellen.py`; `papier/tekenen.py` maakt er SVG van (1 functie per model in
    `TEKENAAR`, maten in mm, zwart-wit; `_kolommen` in `papier/pagina.py` zet ze naast elkaar als ze passen). `bladvorm.opgelost(v)` geeft hetzelfde model met het antwoord erin, voor het antwoordblad. Vorm `TEKEN` = het kind tekent zelf.
  - **Een beeld uit tekens** (1.43.0): wat op het scherm een tekenfiguur is (een figuur, Venndiagram, turven, stippen), leidt `kern/bladfiguren.py` af uit de vraag.
    Nieuwe tekening in `wiskunde/figuren.py`? Dan ook een in `bladfiguren.py`; `tests/test_afdrukken.py` bewaakt dat.
  - **Verfijnen** (1.44.0): `kern/verfijnen.py` heeft per onderwerp hoogstens 3 `Keus`en; elke `Optie` heeft een naam en `past(vraag)`. `blad._los` zeeft daarmee de vragen
    van het gewone onderwerp. De code krijgt er 4 letters bij, alleen als er verfijnd is. **De volgorde van de opties ligt dus vast**: een nieuwe komt achteraan.
  - **Het logo** (1.45.0): `kern/logo.py` leest 1 afbeelding uit `Documenten/Zevenmijl/Logo` en kijkt de eisen na in het bestand zelf (geen svg: daar kan een script in
    zitten). Het zit als tekst in de HTML. Er wordt niets van bewaard in de databank.
  - **Een toets op papier** (1.46.0): `kern/toetsen/papier.py` maakt van een `Publicatie` een `Papier` (delen, groepen, punten) met de vaste nummers van de toets;
    `pagina.toets` tekent het, `terminal/schermen/toetsdruk.py` is het scherm. Elk onderwerp dat in een toets mag, moet op papier kunnen
    (`tests/test_toets_papier.py`); kan een vraag het toch niet, dan zegt het programma welke en maakt het geen blad.
  - **De noodmap** (1.47.0): `kern/noodmap.py` verdeelt domeinen (`Stof`, van het scherm) over 5 dagen met gewone bladen; `pagina.noodmap` en `pagina.noodmap_antwoorden`
    maken de 2 bestanden, `terminal/schermen/noodmap.py` is het scherm. Een vraag die al op een vorige dag stond, geeft een ander startgetal. De keuzes staan per leerjaar
    in `algemeen` (`noodmap:<leerjaar>`): bewaard wordt wat **uit** staat, dus een nieuw domein staat aan.
  - `curriculum.bladen()` geeft de onderwerpen van een domein. Een nieuw onderwerp in het leerplan komt vanzelf in het menu Afdrukken.
- `leeravontuur/terminal/` = alleen weergave en invoer (curses).
  - Kleuren uitsluitend via rollen uit `terminal/thema.py`. Geen `color_pair`/`COLOR_` elders
    (een test bewaakt dit). Juist/fout krijgt altijd ook een symbool (✔ ✘ !), want er is een
    kleurenblind-thema.
  - **Eigen kleuren in elke terminal** (1.58.0): `thema._ACHTER` en `_TEKST` zijn de achtergrond en de tekst van het programma (`Scherm.pas_toe` zet ze met `bkgd`), en elke
    kleur is een vast nummer vanaf 16 uit het 256-palet. De kleuren 0 tot 15 en -1 kiest de terminal zelf: gebruik ze niet. `terminal/achtergrond.py` vraagt vóór curses
    de kleur van de terminal (OSC 11): is die al donker, dan staat `thema.eigen_achtergrond` uit en blijft haar achtergrond. Alleen *geen kleur* volgt de terminal; met 8 kleuren
    vallen de namen terug op zwart en wit. `tests/test_contrast.py` eist in elk thema een contrast van 4,5 voor elke rol (een rand: 3).
  - Een rode melding heeft altijd een symbool: `werkwijze.met_symbool` (!) en `werkwijze.tweede_kans` (✘).
  - Elk klikbaar element registreert een klikzone (`scherm.zones.voeg`) met dezelfde actie als de toets.
    Muis en toetsenbord delen zo één codepad.
  - Speciale tekens worden in ASCII-modus 1-op-1 vervangen (`terminal/tekens.py`); voeg nieuwe tekens daar toe
    (een test controleert elk teken in de code en de inhoud; letters met een accent worden de gewone letter).
  - Een teken dat moet opvallen in een tekst uit de kern (bv. welke 2 bedoeld is in "Hoeveel is de 2 waard in
    2 309 540,527?", #75): de kern zet de plaats in `Vraag.nadruk` (geen kleur); het scherm tekent
    `tekens.markeer(v.tekst, v.nadruk)` en `Scherm.put` zet dat teken omgekeerd (de rol eromheen met `A_REVERSE`
    omgedraaid, dus ook zonder kleur en op de band). De tekst blijft even lang: afbreken, lucht en afknippen werken.
  - Alles moet passen in 120×30.
  - De kleinste en de beste maat (120×30 en 120×40) staan op één plaats: `kern/schermmaat.py` (`MINIMUM`, `BESTE`);
    `terminal/indeling.py` (`MIN_B`, `GRENS_B` …) en `terminal/scherm.py` nemen ze over. Bij het opstarten, vóór het
    titelscherm en alleen onder 120×40, toont `App.venster_maat` het scherm **Venster** met de teksten van
    `schermmaat.regels(b, h)` (live bij KEY_RESIZE; Esc = stoppen). Onder het minimum gaat het vanzelf verder zodra het past; daarboven is Enter = verder. Daarvóór, nog vóór curses, vraagt `terminal/venstermaat.py` de terminal zelf om het minimum als het venster kleiner is. Niet bij "Stoppen op slot" (meteen
    naar het kind) en niet bij een terugkeer naar het titelscherm. In de schermtests (`NepScherm`) staat het uit,
    behalve met `NepScherm(..., schermmaat=True)` (`TestVenster`).

## Gegevens, opslag en stabiliteit
- Hiërarchie **Vak → Domein → Vaardigheid** (`kern/vaardigheden.py`). Elke vaardigheid heeft een
  **leerlijn** in `leeravontuur/inhoud/leerlijnen/<id>.json` met parameters per leerjaar.
- **Niveaus zijn relatief** tegenover het leerjaar van het kind: Makkelijk −1, Normaal 0, Moeilijk +1,
  Heel moeilijk +2 (`kern/leerjaren.py`). Een nieuw leerjaar = vooral leerlijn-data aanvullen.
- Exact rekenen met `Decimal`/`Fraction`, nooit met float.
- **Opslag:** alles wat bewaard wordt, gaat via `kern/opslag.py` (SQLite, bestand `leeravontuur.db` in de datamap).
  Schemawijzigingen = een nieuw script achteraan in `MIGRATIES` (nooit een oud script aanpassen).
  Antwoorden worden alleen toegevoegd, nooit aangepast (een trigger bewaakt dat). Elk record heeft een UUID.
  Elke oefening loopt via een `kern/sessie.py`-`Sessie` (`vraag_getoond()` → `antwoord(...)`), zodat tijd,
  vraagsleutel en diagnose altijd bewaard worden.
- **Stabiliteit** (een kind mag nooit een crash of verloren werk zien):
  - Lezen uit de databank via `Opslag._lees`/`_een` (geven bij een fout een standaardwaarde), schrijven via
    `_schrijf`. JSON uit de databank via `_json`. Reservekopieën in `reserve/` (per dag, vóór elke migratie);
    een beschadigd, leeg of verdwenen bestand wordt automatisch hersteld uit de nieuwste goede kopie. Een kopie vervangt de vorige pas als ze
    nagekeken is (`_goed`: heel, en minstens één kind); de nieuwste is die met het hoogste volgnummer (`user_version`), niet met de laatste datum.
  - Lukt bewaren niet, dan weet `Opslag` dat (`bewaart`, `net_mislukt`, `iets_kwijt`). `Scherm` waarschuwt dan bovenaan elk scherm en houdt in `lezer` een
    eerste regel met "✔" en regels met "★" tegen (`Scherm.eerlijk`). Een nieuwe bevestiging begint dus met "✔ ", een beloning met "★ ".
  - Een kind wissen (`Opslag.verwijder_kind`): elke tabel met een `kind_id` en elke sleutel in `algemeen` met het id van het kind, ook in de reservekopieën.
    Nieuwe gegevens van een kind krijgen dus altijd zijn id in de sleutel. Een nieuw bestand buiten de databank krijgt een eigen `wis`; `tests/test_echt_gewist.py`
    zoekt de naam in alle bestanden.
  - `Onderwerp.maak` gebruikt `jaar_voor` (nooit parameters `None`); `maak_herhaling` mag nooit crashen.
    `onderwerp_van_sleutel` moet elke eigen sleutel aankunnen (let op ':' in de sleutel).
  - Toetsen: getypte tekens met een code van een curses-toets (257–511, bv. œ) komen als `("teken", ch)`.
    Gebruik `scherm.teken_van(k)` om een getypt teken te krijgen, nooit `chr(k)` op een toetscode.
  - Het gebruikslog (`kern/gebruikslog.py`, `gebruikslog.jsonl`): een eigen bestand naast de databank, zonder namen of
    scores; schrijven geeft nooit een fout. Een nieuwe weg naar een onderwerp die niet langs `navigatie.start` gaat,
    meldt het zelf met `app.gebruik.onderwerp(id)`.
  - Vangnet: een fout in een scherm → `App.oeps` (fouten.log via `kern/foutlog.py`, terug naar het hoofdmenu).
    `--debug` of `LEERAVONTUUR_DEBUG=1` zet het vangnet uit. In een test met `terminal/nepscherm.py` staat het altijd uit (`foutlog.streng`): een
    onverwachte fout maakt de test rood. Test je het vangnet zelf: `mock.patch.object(foutlog, "streng", False)`. Slotbestand tegen twee keer openen: `kern/slot.py` (het besturingssysteem houdt het vast, dus na een crash of stroompanne is het vrij). `Opslag.leest` is False als lezen niet lukte: niets gevonden is iets anders dan niet kunnen lezen.
  - `tests/test_stabiliteit.py` (elke generator × elk leerjaar, herhaling over leerjaren, databank, vangnet en de
    aapjestest) moet groen blijven. Langer zoeken: `LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=40` en
    `LEERAVONTUUR_AAP_RONDES=15`. In de CI krijgt elke run nieuwe zaadjes (`tests/ci.py`); naspelen met `LEERAVONTUUR_AAP_BEGIN`, het getal staat in de log.
- Instellingen staan per kind in de databank. Startargumenten (`--kleurenblind` …) gelden voor die sessie
  en worden niet bewaard (`App.voorrang`).
- Tijd altijd via `kern/klok.py` (tests zetten de klok vast). Een bewaard tijdstip kan in de toekomst liggen, als de klok van de computer ooit voorliep: wie er
  verder mee telt, gebruikt `klok.niet_later` of laat het niet meetellen.
- Een scherm vangt een onverwachte fout alleen op als ze ook in het logboek komt (`foutlog.schrijf`; bewaakt door `tests/test_architectuur.py`).
- **De naam:** `NAAM` in `leeravontuur/__init__.py`, en nergens anders (`tests/test_oude_naam.py`). Tot 1.51.0 heette het programma Leeravontuur. Wat
  je niet ziet, houdt de oude naam, want anders raakt iemand zijn werk kwijt:

  | Blijft | Waarom |
  |---|---|
  | het pakket `leeravontuur/`, `leeravontuur.py`, de repo | elke snelkoppeling, kopie van git en oude versie wijst ernaar |
  | de gegevensmap, `leeravontuur.db`, de reservekopieën | daar staat het werk van het kind |
  | `leeravontuur.lock` | zo kunnen een oude en een nieuwe versie nooit samen open |
  | `LEERAVONTUUR-TOETS-1`, `LEERAVONTUUR-KLAS-1`, `leeravontuur-herstel-1:` | oude toetsen en ontgrendelcodes blijven werken |
  | alle `LEERAVONTUUR_…` | scholen, CI en tests gebruiken ze |
  | de map `Documenten/Leeravontuur` | wordt nog gelezen (logo, toetsen); nieuwe bestanden komen in `Documenten/Zevenmijl` |
- De laars: de tekening staat één keer in `kern/laars.py`, in 2 kleuren en apart in één kleur. Daaruit komen het titelscherm, de laars
  onderaan elk blad, het icoon van het klokvenster en, met `python3 tools/icoon.py`, de bestanden in `inhoud/icoon/`
  (`tests/test_laars.py` wordt rood als die niet meer kloppen).
- Het titelscherm (`terminal/titelbeeld.py`): `beeld()` maakt het hele landschap zonder curses (rijen van vakjes), `teken()` zet het neer.
  `App.startscherm` doet de beweging, met *Animaties* aan. De lucht volgt `klok.nu()`. Zonder 256 kleuren, in ASCII of met hoog contrast
  is het een eenvoudig beeld met rollen van het thema. De titelbalk is hier weg, dus tekent `Scherm.meld_niet_bewaard` de waarschuwing.
- Avatar: pixel-art als data in `inhoud/avatar/onderdelen.json`, samengesteld door `kern/avatar.py` (raster van
  '#rrggbb'/None), getekend door `terminal/avatar.py` (▀-halfblokken; kleurparen via `thema.pixel`). `dy`, `open` en `klein` staan
  uitgelegd bovenaan de JSON. `teken_klein` geeft dezelfde avatar als figuurtje van 14 × 10, voor de kaart van het dagboek (`werk/avontuur.md`).
  Het oefenmaatje (`terminal/maatje.py`) gebruikt de pixel-avatar waar plaats is, anders een tekstgezichtje.
  Een achtergrond (16×16, achter alles) en een huisdier (5 breed, onderaan links) hebben een eigen palet. Een terminal
  met minder dan 256 kleurparen toont geen achtergrond; `thema.nieuw_beeld` maakt paren vrij bij elk nieuw scherm.
  De optionele lagen gezicht, kleding, handvoorwerp, aura, achtergrond en huisdier staan ook in avatarconfiguratie en outfits; oude
  configuraties krijgen voor nieuwe lagen automatisch `None`, zonder databankmigratie.
  Nieuwe onderdelen: tests controleren het raster, het gezicht, de ankers en combinaties van de lagen.

## De vaste werkwijze
- **Spiekbrief = Leerstof** (de ontwikkelaar, 3/12/2026; in het programma sinds 0.35.1): het kind en de ouder lezen overal
  "Leerstof". In de code blijft de naam `spiekbrief` (klassen, methodes, `Hulp.spiekbrief`, de toets `SPIEK_TOETS`):
  bewaarde ids en namen worden niet hernoemd. Een nieuwe tekst op het scherm zegt dus "leerstof".
- **De vaste werkwijze** (elke oefening dezelfde, zodat het kind niet verloren loopt): lees, klad (`Tab`), antwoord;
  **F1** (`scherm.HULP`; niet `?`: dat typt het kind in zijn klad als vraag aan zichzelf, `KladRegel.vraag`) =
  getrapte tips (`Onderwerp.tips`), na de laatste tip de spiekbrief bij het kopje van de vraag
  (`Onderwerp.spiek_kop`/`kop_op_spiekbrief`; een test kijkt na dat elk kopje bestaat; Esc = terug naar de vraag),
  daarna weer tip 1; fout = één tweede kans (niet bij janee/vergelijk/keuze en objecten met een
  eigen stappenlogica: `GEEN_TWEEDE_KANS` in `terminal/werkwijze.py`, voor een invoer-object het attribuut
  `geen_tweede_kans = True`), daarna "Zo kan het:" in klad-regels, met het
  eigen klad ernaast (de klad-kolom, `OefenScherm.teken_klad`: ✔ ✘ en ! waar `analyseer` een denkfout ziet). Het klad
  is één onderdeel voor alles: `terminal/kladblad.py` (ook in het vraagstuk). **Elk nieuw rekenonderwerp** zet
  `klad = "ja"` (of `"verplicht"`, met `klad_klaar`) en geeft `oplossing(v)` in klad-regels (`kern/klad.stap`,
  `oplossing_van`, `fout_pad`); `tests/test_werkwijze.py` kijkt na dat elke regel klopt en op het antwoord eindigt.
  De terminal vraagt de oplossing altijd via `oplossing_of_niets` (een fout komt in het logboek, nooit bij het kind).
  Het klad-nakijken tegenover een oplossing is `kern/klad.analyseer` (ook voor vraagstukken). In een vraagstuk
  geldt ook de **herkomstregel** (`bekend`, via `analyseer_klad`): een regel die op een stap uitkomt, mag alleen
  getallen gebruiken uit het verhaal, de stappen, een regel erboven of `OMREKENEN`; anders `vs_herkomst` ("waar
  komt 20 vandaan?"). Splitsen mag (verzonnen getallen die samen een bekend getal maken). Een andere juiste weg
  met eigen tussenuitkomsten zet een structuur in `Bouw.ook_juist` (geen fout pad).
  Weggaan midden in een vraag (nog niet nagekeken) of een snelrekenronde: een oefenscherm zet `with s.bewaak(actief,
  ses)`; dan vragen **Esc en de broodkruimel** (ook vanuit de spiekbrief) vanzelf eerst "Wil je stoppen?"
  (`Scherm.bevestig`, "Nee" gekozen; Nee = `KEY_RESIZE`, de tijd erin telt niet mee via `Sessie.pauze`). Esc in een
  deelscherm (`@deelscherm`: menu, lezer, invoer, kader) is van dat deelscherm. Een nieuw oefenscherm doet hetzelfde.
  Een gestopte reeks met al minstens één antwoord toont het resultaat van wat gedaan is (`na_reeks(..., gestopt)`:
  "Je stopte na 2 van de 10 vragen."). Esc of Stoppen in het hoofdmenu = het titelscherm (`App.start` is een lus:
  titelscherm → Wie ben jij? → hoofdmenu); Esc op het titelscherm sluit het programma.
- **Een reeks die nog niet af is** (1.3.0, `kern/lopend.py`): elke reeks via `Oefenaar.speel` staat van de eerste vraag af in
  `algemeen`, in twee stukken: `reeks:<kind>:<id>` (de vragen zelf, ingepakt met `kern/bewaarvorm.py`) en `stand:<kind>:<id>` (de
  antwoorden, de pot, de toetsen van de vraag van nu). Hoogstens `lopend.MAX_OPEN` per kind.
  - **Bewaren:** antwoord, punten, herhaalbak en stand samen in één transactie (`Opslag.samen`, via `Oefenaar.bij_antwoord`);
    elke toets in de vraag van nu ook (letters en cijfers hoogstens één keer per seconde).
  - **Terug:** `schermen/reeksen.open_weer` maakt het scherm van toen en `vraag_lus` speelt de bewaarde toetsen opnieuw af op een
    getekend scherm: zo komen klad, tips en tweede kans terug zonder code per soort vraag. Een nieuwe soort vraag hoeft
    dus niets te doen, zolang ze door de lus loopt. Zou een bewaarde toets de vraag nakijken, dan begint ze opnieuw
    (`HerspeelFout`): er wordt nooit een antwoord bewaard dat het kind nu niet gaf.
  - **Een vraag** (`Vraag.data`, de modellen) mag alleen gewone gegevens en dataclasses uit de kern bevatten; `tests/test_lopend.py`
    kijkt dat na voor elk onderwerp en vergelijkt het scherm van vóór en na.
- **Eén vraag-lus** (0.43.2): elke soort vraag loopt door `Oefenaar.vraag_lus` (tekenen, de knoppen na het
  nakijken, Esc, de spiekbrief scrollen) en bewaart met `Oefenaar.bewaar_antwoord` (de punten, het maatje);
  `zonder_uitslag` en `zonder_f1` zijn de regels van een examen. Per soort (`_stel_gewoon`, `_stel_rooster`,
  `_stel_vraagstuk`, `_stel_vraag_scherm`) verschillen alleen de knoppen, het tekenen en wat een toets doet. Een
  nieuwe soort vraag maakt geen eigen lus.
- **Teksten voor het kind** staan in de kern: `kern/werkwijze.py` (lof, de hint per soort invoer, onleesbaar, de
  tweede kans, de koppen na het nakijken, `tip_titel` "Tip 2 van 3"), de tips van een vraagstuk in
  `kern/wiskunde/vraagstukken.py` (`tip`, `speur_vraag`). Een test (`TestTekstenInDeKern`) kijkt na dat de terminal
  geen eigen kopie heeft. Een melding en de hint eronder tekent elk scherm met `vak.melding_hint`.
- **Op volgorde zetten** (`OrdenInvoer`, 1.76): aanklikken in de juiste volgorde, nog eens = terug, pijltjes = een plaats opschuiven; Enter pas als alles in de rij
  staat. Hetzelfde voor getallen, woorden, stukken van een zin en zinnen, en zoals het voorbeeld op de website.
- **De kiesrij** (1.76): heeft een vraag maar een paar mogelijke antwoorden, dan geeft `Onderwerp.kleine_keuze(v)` ze (bij Spelling in stappen
  `Stap.keuzes`) en staan ze onder het antwoordvak (`terminal/kiesrij.py`). Een klik of ←→ zet er een in het vak, zoals typen; Enter kijkt na. Een
  nieuwe soort vraag met een paar vaste antwoorden geeft ze daar ook.
- **Woordenlijst** (dezelfde naam = hetzelfde begrip):

  | Naam | Wat |
  |---|---|
  | `melding`, `melding_rol` | wat er na een toets of Enter onder het antwoord staat (rol: `fout`, `goed`, `accent`) |
  | `kans_melding` | het hulpje na de eerste fout (de tweede kans) bij een invoer-object; gaat vóór `obj.melding` |
  | `hint`, `hint_tekst()` | de vaste uitleg hoe je typt (dim, onder de melding); `hint_tekst()` als ze per stap verandert |
  | `tiptekst`, `tip_getoond`, `aantal_tips` | de tip van F1, het nummer in de rand en hoeveel tips er zijn |
  | `tab_tekst()` | Taal: de klikbare tekst in de rand van Vraag voor Tab ("Tab stappen", "Tab vrij") |
  | `randtekst()` | een invoer-object: de tekst in de onderrand van Vraag ("typrichting ←") |
  | `kop`, `rol` | na het nakijken: ✔ of ✘ met de tijd en de punten |
  | `uitleg`, `uitleg_na` | na het nakijken: "Wat ging er mis?" (`uitleg_na` = wat het object zelf toont) |

## Nieuwe onderwerpen en soorten invoer
**Na een nieuw woord in `inhoud/` of in een tekst in de code:** draai `tools/woordcontrole.py` (elk woord langs een woordenboek; hoe, staat bovenaan het bestand).
Lees elk onbekend woord: verbeter het of keur het goed. `tests/test_woordcontrole.py` blijft rood tot dat gebeurd is, en heeft zelf geen
woordenboek nodig. **Getallen in een verhaaltje kunnen echt:** een grafiek (`Grafiek.hoogste_stap`), een ding met een prijs (`DINGEN`), een
verhouding (`Tabel`, `Drie`) en elk item in `werelden.json` hebben een verplichte grens.

- **Nieuwe onderwerpen** maak je als subklasse van `kern/onderwerp.Onderwerp` (maak_met, uitleg, tip, diagnose,
  onderwerp_van_sleutel, vast) + een leerlijn-JSON + import in `kern/catalogus.py` + een regel in het leerplan
  (`terminal/curriculum/<vak>.py`, zie "Menu's"). Het scherm is dan
  automatisch `terminal/oefenaar.py` (vrij, reeks, rapport, fouten opnieuw, herhaalbak, punten, maatje).
  Maten (eenheden omzetten) speelt ook in de Oefenaar: `kern/wiskunde/eenheden.Maten` (zelfde namen als een Onderwerp; een
  `Omzetting` wordt een `Vraag` met `invoer="eenheid"` of `"tabel"`) en de invoer-objecten in `terminal/tabel.py`, die
  hun inhoud in het vak Vraag zelf tekenen (`eigen_scherm`). `terminal/schermen/eenheden.MatenOefenaar` heeft alleen
  wat Maten anders heeft (zelf kiezen, het niveau, de tabel in het resultaat). De tabel is data (`TABELLEN` in `kern/wiskunde/eenheden.py`):
  een eenheid kan meer vakjes hebben (oppervlakte 2, volume 3) en aliassen (ha, l …) via `ALIASSEN`.
  Een `Vraag` kan `invoer="janee"` (typ ja/nee), `"lijn"` (aanduiden op de getallenlijn, met zoom),
  `"rooster"` (cijferen onder elkaar) of `"staart"` (staartdeling stap voor stap) hebben, en een visueel
  `model` uit `kern/modellen.py` (alleen data: Getallenlijn, Rooster, Staartdeling). De terminal tekent het:
  `terminal/modellen.py` (getallenlijn) en `terminal/rooster.py` (invoer-objecten voor rooster en staartdeling).
  `p` zet in het rooster de plaatswaarden aan (`Rooster.plaats_naam`, `PLAATSEN`; niet bij × met een komma), per
  kind bewaard in `Instellingen.plaatswaarden` (de Oefenaar geeft de keuze door en bewaart ze).
  Hulp per vakje komt uit `Onderwerp.kolom_hulp`, diagnose uit alle rijen uit `Onderwerp.diagnose_rijen`.
  De staartdeling per niveau (#17): Makkelijk = de vraag per stap, Normaal = alleen de soort stap (typen in de deling,
  `Staartdeling.tekening`), Moeilijk en Heel moeilijk = op papier: het kind schrijft alles zelf
  (`Staartdeling.papier`, `controles`, `nakijken_papier`); juist of fout en de meldingen komen uit
  `Delen.papier_nakijken` en `Delen.papier_hulp` (F1 = alleen het blok met een redeneringsfout).
  Verder: `"duur"` (typ `2 u 15 min`) en `"klok"` (typ `11.15`), beide in `kern/wiskunde/grootheden.py`; `"klok"`
  toont het getypte op een digitaal klokje (`terminal/digitaal.py`, wat erop staat komt uit `klok_cijfers`; compact
  naast een hoog model);
  de klok (`kern/wiskunde/klok.py`): model `Wijzerklok` (in het klokvenster, of pixels in
  `terminal/modellen.teken_klok`, in ASCII `#` = uur en `*` = minuten), `"wijzers"` (zet de wijzers: `KlokInvoer` in `terminal/balk.py`) en `"klokwoord"` (typ
  "vijf voor half vier": `klok.woorden`/`lees_woorden`); tijden zijn minuten na middernacht, een wijzerklok kijkt
  modulo 720 na;
  `"woord"` (een soort hoek typen) en `"coord"` (een kruisje op de schatkaart, `terminal/balk.py`); de meetkunde-modellen
  `Figuur` (cm²-rooster), `Kaart` (schatkaart of assenstelsel) en `Hoek`; `"breuk"` (typen: `lees_breuk` geeft een `GetypteBreuk` die de vorm bewaart), `"vergelijk"` (<, >, =),
  `"balk"` (arceren op de breukbalk), `"snij"` (elk stuk van een balk in kleinere stukken snijden, 1.20) en `"veld"` (kleuren in het honderdveld), alle drie in `terminal/balk.py`. Nakijken gaat via `Onderwerp.nakijken` (standaard
  `==`; een breuk telt op zijn waarde, behalve als `data["vereenvoudigd"]` de eenvoudigste vorm eist).
  `Vraag.model_na` wordt pas na het nakijken getoond (uitleg die het antwoord verklapt). Modellen worden getekend
  via `terminal/modellen.teken_model`; is een model hoger dan 7 rijen, dan komt de feedback ernaast (een
  invoer-object vraagt dat met het attribuut `naast = (rij, kolom)`).
- **Een deel van een onderwerp apart oefenen** (0.99.12, Getallenkennis): een subklasse met een eigen `id`, `naam`
  en `spiek_kop` (`Getallenkennis(Plaatswaarde)` in `kern/wiskunde/getallen.py`) en een eigen leerlijn die alleen
  die `soorten` geeft (`relatie`, `spin`). Geen nieuwe logica; het oude onderwerp blijft zoals het was.
- **De spin** (1.37.0, #295, `terminal/spin.py`): een vraag met invoer `invultabel` en `data["vorm"] == "spin"` krijgt `SpinInvoer`: dezelfde vakjes,
  hetzelfde antwoord en nakijken als `InvultabelInvoer`, alleen anders getekend. Past ze niet in het vak (de leraar kijkt een toets na, met
  de uitwerking ernaast), dan blijft het de tabel. Knipperen gaat via `wacht_ms()` van de vraag-lus, zonder eigen lus.
- **Spiekbrieven breken** met `terminal/tekst.regels` (zoals meldingen): een getal (10 000), een bedrag of een maat
  blijft op één regel. Het vak Leerstof licht het stuk van de vraag op van het kopje tot de eerste lege regel: zet
  binnen één stuk dus geen lege regel (tussenkopjes in de rol `bold`). Hoort bij een vraag maar een deel van dat stuk, geef dan in
  `Onderwerp.regels_bij(v)` hoe die regels beginnen (`kern/licht.py`, 1.61.1); verklapt zo'n regel iets, zeg dan in `regels_vanaf(v)`
  vanaf wanneer: na een tip of een fout, of pas na het nakijken. `tests/test_licht.py` kijkt na dat elk kopje en elke regel op het blad staat.

## Vraagstukken
- **Vraagstukken** (`kern/wiskunde/vraagstukken.py`): een verhaalmachine = rekenstructuur (Python: getallen en
  stappen als `Rekenstap`) × wereld (`inhoud/vraagstukken/werelden.json`) × verwoording (`zinnen.json`, sjablonen
  van `kern/verhaal.py`). De foute paden (denkfouten) volgen automatisch uit de stappen; het klad leest
  `kern/klad.py`. Het onderwerp (voor herhaling) is de structuur, zodat herhalen een andere wereld geeft. `Verhaal.soort`
  (`getal`, `klok`, `duur`) zegt hoe het antwoord gelezen wordt; tijd rekent in minuten, en het klad kent
  tijdstippen (`9.45 u`, `9:45`; `20:10 = 2` is een deling). Invoer
  `"vraagstuk"` = `terminal/vraagstuk.py` (4 stappen). Haakjes in de Oefenaar voor zo'n invoer-object:
  `geen_tweede_kans` (het object kijkt zelf na), `vraag_is_zin` (geen " ?" in het rapport), `extra` (bewaard bij het
  antwoord en gebruikt voor de punten) en `uitleg_na`. `tests/test_vraagstukken.py` maakt elke structuur in elk leerjaar en kijkt na
  dat het verhaal klopt, past (4 × 56 tekens) en mooi uitkomt. De Speurneus (invoer `"speur"`, model `Speur`)
  maakt van een fout pad (of een rekenfout) het klad van een ander kind; Schatten (invoer `"keuze"`, model
  `Keuze`) gebruikt de controle-regel van het vraagstuk. Beide bouwen op `VRAAGSTUKKEN.maak_met`.

## Punten, wachtwoorden, rapporten en het slot
- **Regelmaat** (1.4.0, `kern/regelmaat.py`): `Sessie.antwoord` kijkt na elk antwoord of het dagdoel (`Instellingen.dagdoel`,
  minuten uit `tijd_ms`, hoogstens 3 per vraag) of het weekdoel gehaald is. De regel in het puntenlogboek (`dagdoel:JJJJ-MM-DD`,
  `weekdoel:<maandag>`) is ook het bewijs dat een dag gehaald is: geen migratie, geen tweede keer punten, en een hoger doel neemt geen
  dag af. `dagdoel_sinds` = vanaf wanneer een lege dag als gemist telt. Deze punten gaan nooit in de pot van een reeks.
- **Tijd in de winkel en de kast** (1.23.2, `kern/winkeltijd.py`): `Instellingen.winkeltijd` minuten per dag samen (0 = geen grens), bijgehouden in
  `algemeen` (`winkeltijd:<kind>:dag`). De terminal speelt een deel met een limiet binnen `Scherm.met_wekker`: de titelbalk toont wat er nog is en
  `toets()` geeft `TijdOp`, ook zonder toets. Wat niet telt en niet afgebroken mag worden (een aankoop, F12), staat in `Scherm.wekker_stil`.
- **Badges** (1.6.0, `kern/badges.py`, de lijst in `inhoud/badges.json`): bijna alles wordt geteld uit wat al bewaard is; enkel afgemaakte reeksen
  en uitdagingen hebben een teller (`teller:<kind>:…` in `algemeen`). Verdiend = `badge:<kind>:<id>`. `App.nieuwe_badges` kijkt in het
  hoofdmenu en in het resultaat van een reeks. Een item bij een badge gaat gratis naar `bezit` en staat niet in `winkel.json`.
- **Dagboek** (1.56.0, `kern/dagboek.py`, de plaatsen in `inhoud/dagboek.json`): `Lopend.antwoord` roept bij een volle reeks `dagboek.reeks_af` op, zonder de
  score. In `algemeen` staat per kind `dagboek:<kind>:blad:<nr>` (de id van een gelezen plaats), `:verdiend` (hoeveel, en op welke dag) en `:keuze`. Er
  wacht hoogstens één bladzijde. Een gebied heeft een eerste en een laatste plaats, en `laat` = plaatsen die bijna de oplossing verklappen. Een nieuw gebied
  is een blok in de JSON, met ids die met de naam van het gebied beginnen, een tekening van het land (`land`) en een plek op de grote kaart (`zee`, 1.75.0). De kaart rekent `terminal/eilandkaart.py` uit (kleurnummers of gewone tekens),
  `terminal/schermen/dagboek.py` tekent. `thema.halfblok` tekent zuinig met kleurparen.
- Punten: regels in `kern/punten.py`; een `Sessie` kent de punten per antwoord toe; elk punt staat in het logboek.
- **De pot** (1.3.0): in een reeks gaan de punten eerst naar `Sessie.pot` (een `lopend.Lopend`) en pas als de reeks af is naar
  het logboek (`Stand.betaal_uit`). Laat het kind een reeks vallen (`laat_vallen`), dan krijgen haar sessies een
  `vervallen:<kind>:<sessie>` en slaat `Opslag.al_juist` ze over: haar vragen kunnen weer punten geven. Kan een reeks niet meer
  open, of loopt het programma 3 keer vast in dezelfde vraag, dan wordt de pot gewoon uitbetaald.
- Wachtwoorden en pincodes alleen via `kern/wachtwoord.py` (pbkdf2, formaat met methode en iteraties).
- **Wachtwoord vergeten** (0.99.15, `kern/herstel.py`): vraag en antwoord via Solve It Now. `--wachtwoord-vergeten`
  toont een willekeurige vraagcode (`HV-…`, bewaard in `algemeen` als `herstel_vraag`); de ontgrendelcode (`HO1-…`) is
  een Ed25519-handtekening over `leeravontuur-herstel-1:` + de vraag, gemaakt met `tools/licentie_maken.py
  --ontgrendel` en de geheime sleutel (alleen bij de ontwikkelaar). Het programma kent alleen `herstel.PUBLIEKE_SLEUTEL`
  (vast in de code, geen omgevingsvariabele). Klopt de code, dan worden het wachtwoord en de vraag gewist (eenmalig).
  Rapporten en export zitten in `kern/rapporten.py` (geeft regels met rollen terug; ook het logboek:
  `antwoorden_lijst`, `punten_regels`, `zet_in_herhaalbak` voor Ouder/leraar › Antwoorden, #24); het deel ouder/leraar in
  `terminal/schermen/ouder.py` zet `Scherm.slot` (vergrendelen na inactiviteit).
- **Een datum kiezen** (0.45.0, #105): `kern/datumveld.py` (`DatumVeld`: de cijfers in het patroon `../../....`, de
  cursor, `datum()`, een dag/week/maand verder, `kalender_plekken`, de teksten) en het scherm
  `terminal/schermen/datumkeuze.kies_datum` (het vak, de kalender met de geoefende dagen in de rol `goedvak`, de
  gekozen dag tussen haakjes, een klikzone per dag). Gebruikt in Ouder/leraar › Rapporten › Zelf kiezen.
- **Stoppen op slot** (0.23.2, `kern/stopslot.py`): per kind `Instellingen.stoppen_slot`, open te maken met de
  pin van ouder/leraar (`Opslag.ouder_pin`, 4 cijfers). Zonder pin geldt geen slot (niemand zit vast). `App.start` gaat dan
  meteen naar `vergrendeld_kind` (geen titelscherm, geen "Wie ben jij?"), Esc/Stoppen in het hoofdmenu =
  `App.slotscherm` (Esc of 3× fout = terug), en `zonder_onderbreken` negeert Ctrl-C (ook Ctrl-\ en Ctrl-Z) zolang
  dat kind actief is. Openen: de pin, of `--ouder` › Kinderen › kind › Stoppen op slot.

## Licenties (0.29, werk/licentie.md)
- `kern/licentie.py`: een tijdslicentie per klant (`LA1-…`, JSON + Ed25519-handtekening, `kern/ed25519.py` in zuiver
  Python). `controleer` geeft altijd een `Licentie` (geldig, reden …), nooit een fout. `status(opslag)` gebruikt de
  bewaarde sleutel (`opslag.algemeen("licentie")`) en de laatst geziene datum (de klok terugzetten helpt niet).
  Die datum hoort bij de bewaarde sleutel: zonder sleutel onthoudt het programma niets, en een nieuwere sleutel begint opnieuw. Na het einde werkt alles nog
  `UITSTEL` dagen (`licentie.melding` zegt het bij *Wie ben jij?* en in ouder/leraar). `Scherm.invoer(volledig=…)`: een geplakte tekst mag over meer regels lopen.
- De licenties staan aan (`licentie.ACTIEF`, 1.72.0). Geen omgevingsvariabele zet ze uit; de tests doen dat in `tests/hulp.py`, de afbeeldingen van de handleiding
  in `docs/tools/start_zonder_licentie.py`. Een lege `tot` = voor altijd. `INGETROKKEN` bevat de nummers van sleutels die niet meer werken. Geen geldige licentie:
  `schermen/demo.zonder_licentie` vraagt vóór het titelscherm *Demo*, *Licentie* of (met bewaarde kinderen) *Ouder/leraar*.
- Sleutels maken: `tools/licentie_maken.py`, alleen bij Solve It Now. De geheime sleutel staat buiten de repo
  (`*.key` in `.gitignore`, het script weigert een pad in de repo); het programma kent alleen `PUBLIEKE_SLEUTEL`.
  Er is bewust geen omgevingsvariabele om een andere publieke sleutel te zetten (dan kan iedereen zelf sleutels maken).
- **De demo (1.7.0, `kern/demo.py`)** heeft geen licentie nodig: alles is open, maar niets wordt bewaard. `__main__.speel` start ze met `Opslag()` (in het
  geheugen) binnen `demo.zonder_sporen()`, dat `LEERAVONTUUR_DATA` naar een tijdelijke map zet voor de logboeken. `App.demo` zegt alleen dat het de demo
  is; geen enkel onderwerp of menu kijkt ernaar. Een nieuw bestand buiten de gegevensmap (bv. een export) vraagt eerst `Ouderdeel.mag_bewaren`.
- De grens van een licentie voor n kinderen: `kinderen.vol` zet *+ Nieuw kind* grijs, ook bij de eerste start. Nooit een controle midden in een oefening, en niets wordt gewist.

## Gemengd oefenen (een reeks uit verschillende onderwerpen)
- **Een reeks uit verschillende onderwerpen** (0.24, `kern/reeks.py`; Gemengd oefenen nu, de examens later):
  - thema's = de domeinen van het leerplan (`curriculum.gemengd_themas`, als data aan de kern gegeven; Taal komt er
    vanzelf bij);
  - `kies_onderwerpen` (alleen wat al geoefend werd; gewogen: "fris houden" > bezig > beheerst; hoogstens
    `MAX_NA_ELKAAR` uit hetzelfde thema na elkaar en `MAX_LANG` lange vragen, `Onderwerp.lang`) → `maak_vragen` →
    een `Reeksplan` (vragen + `Hulp`) → de terminal speelt het met `Oefenaar.speel_plan` → `Uitslag` (ook per thema);
  - Maten doet mee als `reeks.MATEN` (dezelfde namen als een Onderwerp); `Oefenaar.stel_vraag` geeft die vraag aan
    het scherm van de eenheden;
  - `Hulp` = de schakelaars (tips, tweede kans, spiekbrief, uitleg na de vraag, herhaalbak, punten via
    `Sessie(punten=False)`); `Hulp.EXAMEN` zet ze uit (getest in `tests/test_gemengd.py`). Een vraagstuk-object heeft
    nog een eigen tweede kans: dat is werk voor de examens;
  - wie de thema's kiest: `Instellingen.gemengd_themas` (het kind) en `gemengd_ouder` (`reeks.ouder_keuze`: kind,
    vast, één keer; "één keer" vervalt met `reeks.na_reeks` als de reeks tot het resultaat kwam);
  - **Gemengd in het menu van een domein** (0.57, Taal › Spelling › Gemengd): een `Onderwerp` zonder eigen opslag
    met de modus `modi.gemengd(domein_id)` → `Gemengd.domein`: dezelfde reeks met dat ene domein als thema,
    `DOMEIN_AANTAL` (10) vragen; met één thema geldt `MAX_NA_ELKAAR` per vaardigheid. Verder kent ze
    (`{"onderwerp": "gemengd", "domein": …}`). Eén helper maakt dat item voor elk vak:
    `curriculum.gemengd_onderwerp(domein_id, label, id_=None)` (label `curriculum.GEMENGD`); sinds 0.99.8 ook onderaan
    elk domein van Wiskunde. Is `<domein>.gemengd` al bezet (Hoofdrekenen: dat is Snel gemengd, snelrekenen), dan
    krijgt het item een eigen id (`wiskunde.hoofdrekenen.door_elkaar`) en onthoudt Verder dat item via `menu`;
  - "fris houden" (`herhaling.FRIS_HOUDEN`, na `FRIS_DAGEN`) staat ook in het rapport.

## Overhoring, toets en examen (`kern/toetsen/`, sinds 1.26.0)
Het plan en de keuzes staan in [`werk/toetsen.md`](../werk/toetsen.md).
- **Een toets hangt nooit af van wat een kind deed.** Alle toeval komt uit een startgetal: `matrijs.maak(regel, leerjaar, niveau, zaad)` geeft altijd
  dezelfde vraag. Een onderwerp gebruikt dus altijd de `rng` die het krijgt, nooit `random` zelf, en geen verzameling (`set`) waarvan de volgorde telt.
- **`matrijs.py`**: een `Regel` = onderwerp (+ maat), aantal per niveau, punten, menu-id en domein; de kern krijgt die 2 laatste van wie het leerplan
  kent. `niveaus` zegt welke niveaus echt bestaan (dezelfde leerstof als het niveau ernaast telt niet, behalve bij Frans: daar verandert de taal),
  `tekort` of er genoeg verschillende vragen zijn (`keer=2` = ook voor een variant B), `oordeel` wat een aantal vragen zegt.
- **`voorstel.py`** maakt de eerste matrijs, **`raming.py`** de duur en de tijdslimiet, **`controles.py`** de meldingen voor de leraar. Alleen een
  dubbele titel van een nieuwe toets is een `STOP`.
- **`automatisch.py`** (1.34.0) kiest de regels uit een vak en een duur, met `reeks.stand` en de eigen tijden van de kinderen. De keuze hangt dus af van wat ze
  deden, de vragen niet: in de toets staat alleen de matrijs.
- **`recept.py`**: `maak` (getypte vragen eerst, nooit 2 keer dezelfde), `naar_recept` en `van_recept` (precies dezelfde toets, of `AndereVragen` met
  de nummers), `orden` (de volgorde van de matrijs: `GEMENGD`, `PER_ONDERWERP`, of leeg bij een toets van vóór 1.48.0, die dan ook haar recept, nummers en
  ID houdt; dat geeft elke vraag haar vaste nummer, ook op papier), `volgorde` per kind en `Toets.id`. Wat van buiten komt, wordt nagekeken: onzin = `ReceptFout`.
- **`afdruk.py`**: de vingerafdruk telt alleen wat het kind ziet en wat juist is, zonder lege velden. Een nieuw veld in `Vraag` hoort er dus niet
  vanzelf bij: ziet het kind het, zet het dan in `_zichtbaar`.
- **Een nieuw onderwerp doet vanzelf mee.** Is het een andere manier van meten (van buiten leren), zet dan `in_toets = False`.
- **Verandert een versie een vraag**, dan wordt `test_oude_recepten` rood (`tests/oude_recepten.json`). Dat mag: zet het in de CHANGELOG en vul bij dat
  recept `anders_vanaf` in.
- **Het kind maakt een toets** (1.27.0): `kern/toetsen/afname.py` bewaart, `terminal/toetsoefenaar.py` (een `Oefenaar`) toont. Alles staat in
  `algemeen` (`toets:`, `afname:`, `toetsvraag:`); de gewone antwoorden, punten en herhaalvragen weten er niets van tot de leraar vrijgeeft.
  - **De toetsen van het kind worden bewaard en opnieuw afgespeeld.** Zo staat elke soort vraag er weer zoals het kind ze achterliet, zonder eigen
    code per soort. Tijdens het afspelen is `zet_alleen` waar: er wordt niets nagekeken of bewaard.
  - **Stil** (`Hulp.TOETS`, `Plaats.stil`): geen teken van juist of fout. Een nieuw invoer-object dat tijdens de vraag iets nakijkt, laat dat weg in
    `zet_stil()`. Neemt Enter waar de cursor staat, zet dan `cursor_is_keuze = True`: wie weggaat zonder te kiezen, koos niets.
  - De aapjestest (`tests/test_toets_afname.py`) doet vanzelf elke nieuwe soort vraag mee.
- **De tijd en het toezicht** (1.28.0): `kern/toetsen/publicatie.py` (de toets op deze computer, haar venster en toetswachtwoord; `start` = binnen,
  vroeg of laat), `kern/toetsen/toezicht.py`, `terminal/toezicht.py` (wachtwoord, reden, pauze, aftellen) en `terminal/schermen/toetsstart.py`.
  - `Toetsklok` is een wekker zoals die van de winkel (`Scherm.met_wekker`): `tik()` telt de toetstijd met de monotone klok en bewaart elke 5 seconden
    dat het kind nog bezig is. Is ze om, dan geeft `toets()` `TijdOp`.
  - `Afname.gebeurd` is de tijdlijn voor het verslag; alles wat de leraar moet weten, gaat langs `Afname.meld`.
  - `App.toets_dicht()` geeft de onderwerpen van een toets die niet af is. Wie een nieuwe weg naar een oefening maakt, kijkt dat na (`navigatie.start`,
    `App.niet_geleerd` en `reeksen.open_van` doen het al).
  - In een toets staat `Scherm.in_toets` aan: `F12` is geen pauze en toont geen oplossing.
- **De leraar maakt een toets** (1.29.0): `kern/toetsen/ontwerp.py` (het `Ontwerp`, na elke stap bewaard als `toetsontwerp:<id>`),
  `terminal/schermen/toetsbouwer.py` (de 6 stappen) en `terminal/schermen/toetsdeur.py` (`--toets`, `--toetsid`, *Mijn toetsen*).
  - Verandert de matrijs, dan houdt `recept.maak(…, houd=)` alle vragen die er nog in passen: wat nagekeken is, blijft nagekeken.
    `recept.vervang` en `recept.zonder` veranderen één vraag (of één hele tekst).
  - `terminal/nakijkoefenaar.py` tekent elke vraag met de code van het kind, in een smaller venster, met de uitwerking ernaast. Een nieuwe soort vraag
    werkt daar dus vanzelf; `tests/test_toets_bouwer.py` toont ze allemaal.
  - `kern/toetsen/nakijken.py` zoekt de denkfouten: het probeert foute antwoorden en houdt wat `Onderwerp.diagnose` herkent.
  - Een proefrit speelt op een `Opslag` in het geheugen.
- **Het verslag** (1.30.0): `kern/toetsen/resultaat.py` (de punten, verbeteren, vrijgeven), `kern/toetsen/verslag.py` (alle tekst en de bestanden),
  `terminal/schermen/toetsverslag.py` en `terminal/resultaatoefenaar.py` (vraag per vraag, bovenop de nakijker).
  - Een afname verandert nooit meer na het inleveren. Wat de leraar doet, staat ernaast: `toetsresultaat:<kind>:<ID>:<poging>`.
  - **Vrijgeven is de enige weg naar `antwoorden`** (`Resultaat.geef_vrij`, alles of niets): modus `toets`, met het uur van toen. Half goed is daar niet
    juist; een lege vraag komt er niet bij, want ze zegt niets over wat het kind kan.
  - `reeks.vraagtekst` is de vraag zoals ze in elk rapport staat; `HELE_VRAAG` zegt bij welke invoer er geen vraagteken bij komt.
- **Delen** (1.31.0): `kern/toetsen/deel.py` (deelcode `LT1-…` = het recept, toetsbestand = de vragen zelf), `terminal/klembord.py` (de opdrachten van het
  systeem) en `terminal/schermen/toetsdelen.py`.
  - Alles komt van buiten: onzin is altijd een `ReceptFout`, met een grens aan de grootte en zonder stuurtekens in de teksten.
  - `tests/oude_deelcodes.json` bewaart oude codes en bestanden; de CI opent ze op Linux en Windows. Een oude code mag ooit weigeren (`anders_vanaf`, en in de
    CHANGELOG), een oud bestand nooit.
- **De klas** (1.32.0): `kern/toetsen/toetsmap.py` en `terminal/schermen/toetsklas.py`.
  - In de map heeft elk bestand één schrijver: `<ID>.klas` en `<ID>.kopie` (de leraar), `<ID>-<kind>-<poging>.werk` (de computer van het kind) en `.terug` (de leraar). Elk
    bestand komt in één keer op zijn plaats. Er is geen slot nodig.
  - **Elke toets komt vanzelf in de map** (1.46.1) als `.kopie`: `toetsmap.kopieer`, telkens de leraar in zijn menu komt. `Publicatie.kopie` onthoudt in welke map ze
    staat; `verander` maakt dat leeg. Zonder toetswachtwoord start ze met dat van ouder/leraar op die computer, en `Toezicht(van_elders=True)` laat een kind er
    nooit zelf een kiezen. Wissen zet `gewist` in de kopie: enkel `kopieen` (terughalen) ziet ze dan nog.
  - Het werk van een kind van elders komt als *gast* in de databank van de leraar (`gast:<kind>` in `algemeen`): `Opslag.kinderen()` geeft geen gasten, dus
    ze staan in geen keuzelijst of rapport. Een kind zonder account is op zijn eigen computer ook een gast.
  - Elke toegang tot de map duurt hoogstens `WACHT` seconden en geeft anders `MapWeg`. `toetspost:…` onthoudt wat al verstuurd is.
  - Wat uit de map komt, is vreemd: pas als er een verslag van te maken is, blijft het staan.
- **Aanpassingen** (1.32.0): `kern/toetsen/aanpassing.py`. Bewaar de maatregel, nooit waarom. De toets (`Publicatie.aanpassingen`, per kind of klasnummer) gaat
  voor op het kind (`Instellingen.aanpassing`); de afname onthoudt wat er gold.
  - In delen (1.33.0): `recept.rustpunten` kiest de plaatsen, `Afname.is_rust` geeft elke pauze één keer.
  - Een spelfout telt niet: `spelfout.misschien` zegt alleen *bijna juist* (`RS.SPELFOUT`, een `?`); de leraar beslist. Na het vrijgeven is wat hij niet
    verbeterde gewoon fout. Bij *meteen* wacht het vrijgeven dan op hem.
  - Meer lucht: `leestekst.paginas_van(model, luchtig=True)`.
- **Het grote bewijs** (1000 toetsen per leerjaar): `LEERAVONTUUR_TOETSEN=1000 python3 -m unittest tests.test_toets_kern`.

## Taal
- **Teksten lezen** (`kern/taal/lezen.py`): een reeks = één tekst. Sinds 1.3.1 kiest het kind eerst zelf (`keuze`: 3 teksten die het
  nog niet las, liefst elk een ander thema; `Oefenaar.kies_tekst`), en volgt na de laatste vraag het `weetje`. Wat al gelezen is,
  komt uit de antwoorden (`opslag.laatst_gezien`); is alles gelezen, dan eerst wat het langst geleden is. Sinds 1.5.0 kan een tekst
  een tweede reeks vragen hebben (`vragen_b`, eigen ids): eerst A, dan B, daarna om beurten (`reeks_van`). Een nieuwe weettekst heeft
  `thema`, `weetje` en `bron_feiten` (minstens 2 bronnen). Een **lange tekst** (1.10.0) heeft het veld `paginas`: elke alinea is
  precies een pagina (dat bewaakt `tests/test_t8_lezen.py`) en de vragen gaan door elkaar over de pagina's. Waar de tekst openligt als een vraag
  begint, staat in de stand van de lopende reeks (`Stand.blad`). `zelf_kiezen = False` voor Tekstsoorten; bij Frans › Korte teksten kiest het kind sinds 1.11 ook zelf (15 per leerjaar).
- Een object met eigen stappen (Zinsdelen, Werkwoordspelling, later Woordsoorten) erft van
  `terminal/stappenhulp.StappenHulp` (tips per stap, spiekbrief, de schakelaars van de `Hulp`); met een denkschema uit de kern `StapVoorStap` (stap, toetsen, Tab).
- **Taal** (0.25, het plan in `docs/taal.md`; de ontwikkelaar: thuis het katholieke leerplan):
  - `kern/taal/zinnen.py`: `Zin` (woorden met hun woordsoort + `Deel`en; volledig ontleed, de pv hoort bij het
    gezegde) en de **haakjes** (`[o De juf] [pv geeft] [lv een boek].`, `lees_haakjes`/`Zin.haakjes`), met fouten in
    gewone taal;
  - `kern/taal/zinnenmachine.py` + `inhoud/taal/woorden.json`: een zinsbouw × de woordenlijst (werkwoordvormen
    uitgeschreven, nooit geraden), de pv past bij het onderwerp en de tijd, `BREEDTE` past op het scherm;
  - `kern/taal/nagekeken.py` + `inhoud/taal/zinnen.json` (0.25.1): de met de hand geschreven zinnen (`zinnen` per
    leerjaar 4, 5, 6, volledig ontleed; `twee` = zinnen met meer dan één pv). De leerlijn zegt hoe vaak ze komen
    (`nagekeken_op_tien`, `twee_op_tien`); de zinsbouw van zo'n vraag is `nagekeken` of `twee_lijst`;
  - **een zin met meer dan één pv** (`Zin.samengesteld`, alleen waar de leerlijn `twee_pv` geeft: Moeilijk): alleen
    de pv's en hun onderwerp zijn aangeduid, met een `|` tussen de deelzinnen (`zinnen.deelzinnen`: elke pv met zijn
    onderwerp; zonder `|` delen de pv's één onderwerp). De stappen zijn "pv" (alle pv's) en "o1", "o2" …
    (`zinsontleding.soort("o2")` = "o"); de machine maakt ze met `maak_samengesteld` (`SAMENGESTELD`);
  - `kern/taal/zinsontleding.py`: de stappen per leerjaar (leerlijn `taal.zinsontleding`), nakijken (ook "er is er
    geen"), de denkfouten (`zo_…`), de tips (de vraag van school, het proefje zonder het antwoord), de uitleg, vrij
    kleuren, verdelen, de spiekbrief (`SPIEK_KOP` per stap) en het `Onderwerp` (invoer `"zinsdelen"`);
  - `terminal/zinsdelen.py`: het invoer-object (stappen, Tab = vrij kleuren, Makkelijk eerst verdelen, een eigen
    tweede kans die `Hulp.tweede_kans` volgt); de kleuren zijn de rollen `z_pv` … `z_bwb` in `terminal/thema.py`
    (als een markeerstift: zwart op de stiftkleur, pv geel, o blauw, lv groen, mv roze, gezegde oranje, bwb paars; de
    afkorting staat er altijd onder, nooit kleur alleen; de cursor is een streep onder de woorden);
  - `terminal/curriculum/taal.py`: een domein zonder onderwerpen = nog niet gebouwd, grijs in het menu.
- **Spelling** (T2–T4, 0.56–0.58): `kern/taal/spelling.py`, één `Spelling`-subklasse per menu-item, de woorden uit
  `inhoud/taal/spelling/*.json` (per woord de regel en het leerjaar; de leerlijn filtert op `max_leerjaar`). Een gat
  staat in de lijst als `"tr[ei|ij]n"` of `"ca[deau|do]"` (de eerste keuze is juist; `gat_uit`, `gat_fouten`); een woord
  zonder gat heeft `fouten` (`{"zee-egel": …}`). De foutmakers (`FOUTMAKER`) geven de foute vormen met hun denkfout:
  dezelfde lijst voor kiezen, de foutenjager en de diagnose. De herhaalbak per woord (`"tk/Mila's"`) of per zin
  (`"hl/hl07"`). Een trema of accent wordt nooit getypt (`met_teken`, `past`); in ASCII-modus zet het scherm
  `ZONDER_TEKENS` en vallen die woorden weg. **Hoofdletters en leestekens** heeft zinnen: `stukken`, `hl_namen` (de
  woorden met een hoofdletter en hun soort), `hl_valkuilen`, `hl_diagnose`, `lt_delen` (één `{x}` per zin). Het
  scherm is `terminal/spellingstappen.SpellingInvoer` (stappen: keuze, typen, een woord aanwijzen, en sinds 0.58
  `woorden`: meerdere woorden aanduiden, het antwoord = de posities "0 3 7").
- **Kaartjes** (T5, 0.59): `kern/kaartjes.py` is een onderwerp uit een nagekeken lijst van vragen
  (`inhoud/…/*.json` onder `"kaartjes"`): per kaartje een vast `id` (de herhaalbak: `"wb/syn01"`), een `soort`, een
  `leerjaar`, `juist` (een tekst bij kiezen, een lijst van alle juiste vormen bij typen) en `fout` (de foute keuzes of
  vormen met hun denkfout). De leerlijn geeft `max_leerjaar` en `soorten`; kaartjes van het hoogste leerjaar komen
  dubbel zo vaak. Een subklasse geeft alleen de vraag (`tekst`), de uitleg, de tips en de spiekbrief: **Woordenschat**
  (`kern/taal/woordenschat.py`: Synoniemen en tegenstellingen, Woorden maken). Het scherm is de gewone meerkeuze of
  het tekstvak (geen eigen scherm). Elke lijst voor het kind wordt nagekeken door een reviewer-agent
  (werk/afgewerkt/autonoom.md).
- **Twee juiste keuzes** (1.2.1): een kaartje kan bij `ook` andere keuzes noemen die ook juist zijn (*Zet je helm op!* is
  gebiedend en uitroepend). `modellen.juiste_opties(model)` is de enige plaats die zegt wat juist is: nakijken, de ✔ op
  het scherm en *was ook juist* (`Kaartjes.bij_juist`) gebruiken die.
- **De kaartjesmaker** (1.2.1, `kern/kaartjesmaker.py`): waar een regel het antwoord geeft, schrijft het programma de kaartjes
  uit: `Sjabloon` × tafereel (`inhoud/…/taferelen.json`: woorden die samen kloppen, nooit gemengd). De lijst is eindig, dus
  een test overloopt elke zin. Het id is `<sjabloon>.<tafereel>` (de herhaalbak: nooit hernoemen). Nu alleen voor Soorten
  zinnen (`SJABLONEN_SZ`): `SoortenZinnen.alle()` = de geschreven kaartjes + de zinnen uit de taferelen, elke soort zin
  weegt even zwaar (`GEWICHT_SOORT`). Beslist de betekenis, dan komen er geschreven kaartjes (`werk/afgewerkt/taal/kaartjesmaker.md`).

## Frans (0.66, werk/afgewerkt/frans/README.md)
- **Kern:** `kern/frans/`. `accenten.py` = typen en nakijken: snelcodes (e' → é, e` → è, e^ → ê, c, → ç …),
  `normaal` (kleine letters, ’ → ', œ → oe, geen spatie na l'), het lidwoord (`lidwoord`, `kaal`) en `gelijk(a, b,
  accenten)`. In de ASCII-modus (`SP.ZONDER_TEKENS`) tellen de accenten niet mee. Geen toetsenbord heeft œ:
  `snelcode` roept `oe_woord` op, dat een heel woord uit `OE_WOORDEN` (soeur, coeur, oeuf …) meteen met œ schrijft
  (0.77, de ontwikkelaar); poème of Noël blijven zoals ze zijn, in ASCII gebeurt het niet.
- **Woordenschat** (`kern/frans/woordenschat.py`): één onderwerp per thema (`frans.woordenschat.<thema>`) uit één lijst
  (`inhoud/frans/woorden.json`, gemaakt en nagekeken als tabel, zie werk/afgewerkt/frans/woordenschat.md). Elk woord
  staat in een Franse en een Nederlandse zin; `fz`/`nz` = het woord zoals het in de zin staat (ook juist: *mange* = eet), `ook` =
  andere juiste Franse vormen, `apart` = nooit samen als keuze, `fout` = een valse vriend. Vormen: `lees_kies`,
  `lees_typ`, `schrijf_kies`, `schrijf_typ` (de leerlijn kiest ze per niveau). Foute keuzes: hetzelfde thema, dezelfde
  soort (zn of niet), geen gedeelde betekenis; te weinig in het thema (werkwoorden) → uit de andere thema's.
  Herhaalbak per woord (`fr/<id>`). **Eerst de officiële lijst** (1.36.0): een woord met `"extra": true` is van ons en komt pas
  aan de beurt als de woorden van de lijst goed gaan (`Woorden.extra_open`); een herhaling ervan komt altijd terug, en op het
  leerstofblad staan ze onder *Extra*. Niveaus: Frans begint in het 5de, dus leerjaar "4" heet "begin Frans, 5de
  leerjaar" (`Onderwerp.jaar_naam`; zonder haakjes, want de kop zet het niveau al tussen haakjes).
- **De spelling van 1990** (1.36.0): wij tonen *aout, diner, plait* zoals de officiële lijst; `FA.gelijk` rekent de oude
  spelling overal ook juist, met één tabel (`accenten._OUD_NAAR_NIEUW`: een nieuw woord met î of û komt daar bij). Het werkwoord
  *diner* heet in de bewaarde groepen nog `dîner` (`"bewaard"` in werkwoorden.json, `werkwoorden.bewaard_als`).
- **Invoer `frans`:** het gewone antwoordvak; na elk teken `FA.snelcode` (terminal/vraag_gewoon.py) en, buiten de
  ASCII-modus, een rij letters met een accent onder het vak (klikzone `("teken", "é")` = hetzelfde als typen). Een zn
  vraagt het lidwoord (de hint `frans_zn`).
- **Kleuren:** de rollen `fr_le` (blauw), `fr_la` (rood) en `fr_l` (l' en les, paars) in `terminal/thema.py`, in elk
  palet; de tekst toont altijd ook het lidwoord en (m)/(v), dus kleur is nooit de enige aanwijzing.
- **De Leerstof naast een vraag:** `Onderwerp.leerstof_tijdens_vraag = False` voor een woordenlijst (ze verklapt het
  antwoord); ze komt dan na de tips (F1) en na het antwoord.
- **Kaartjes voor Frans** (0.67, `kern/frans/kaartjes.py`, `FransKaartjes`): de Taal-kaartjes (`kern/kaartjes.py`)
  met typen in de invoer `frans`, `fr_accent` als "Bijna!", en in ASCII alleen de kaartjes weg waarvan twee keuzes
  zonder accent gelijk zijn. Lidwoorden en naamwoorden (`kern/frans/lidwoorden.py`: `lidwoord`, `deel`, `samen`,
  `bijvoeglijk`, `structuren`, `markeerders`) en Wat hoort er niet bij? (`kern/frans/woordveld.py`). De lijsten in `inhoud/frans/`
  worden gemaakt met een script uit de woordenlijst (het geslacht komt altijd uit de lijst) en met de hand geschreven
  lijsten, en dan nagekeken; ids nooit hernoemen.
- **Woorden aanduiden in een zin** (invoer `spellingstappen`, stap `woorden`): *Hoofdletters* (Taal) en *De -e en de -s*
  (Frans, `kern/frans/markeerders.py`) delen `terminal/spellingstappen.py`. Het onderwerp geeft `alleen_zin`, `stappen`,
  `diagnose_stap`, `juiste_zin`, `gemerkt`, `na_kop` en `gegeven_tekst` (wat bewaard wordt: leesbaar, geen posities).
- **De getallen** (`kern/frans/getallen.py`): `belgisch(n)` en `frankrijk(n)`; nakijken met `sleutel` (spatie =
  streepje). Juist met een opmerking: `Onderwerp.bij_juist(v, antwoord)` (regels onder "Goed!", in vraag_gewoon).
- **`noot`** in de woordenlijst: een opmerking na het nakijken (België en Frankrijk: le dîner, le souper).
- **Werkwoorden** (0.68, `kern/frans/werkwoorden.py`, lijst `inhoud/frans/werkwoorden.json`): elke vorm uitgeschreven;
  zinnen met een vrij onderwerp (`zinnen`) of een vaste persoon en een Nederlandse zin (`vast`, voor *zijn of
  hebben?*). `FrZin` is het model van een vraag (zoals `Zin` bij Werkwoordspelling). De module is zelf een
  stappenmachine met dezelfde functies als `kern/taal/werkwoorden.py` (`stappen`, `nakijken_stap`, `diagnose_stap`,
  `kort`, `uitleg`) en `FRANS = True`: `terminal/werkwoord.py` neemt `o.machine` als die er is (anders de Nederlandse)
  en zet dan de snelcodes, de letterbalk (`terminal/accentbalk.py`) en de spatie aan. Diagnose (`diagnose_vorm`) in
  een vaste volgorde: accent, je/j', infinitief, être/avoir, de vorm van een andere persoon, -er-fouten, onregelmatig.
- **Tijden** (0.69, `kern/frans/tijden.py`): de nabije toekomst, de passé composé, Welke tijd? en Omzetten, uit
  dezelfde lijst (per werkwoord `deelwoord` en `hulp`, per zin `tijden` als de zin niet in elke tijd klopt). `TijdZin`
  is het model van een vraag (`eerste` = de vorm van aller/avoir/être, `tweede` = infinitief of deelwoord, `juiste()`
  met het akkoord bij être); de module is een stappenmachine zoals `werkwoorden.py` (wie → [avoir/être] → eerste woord
  → tweede woord → vorm). Een fout in het eerste woord gaat via `werkwoorden.diagnose_vorm` (dezelfde meldingen als
  F3), het tweede woord eerst via het accent. `zin.boven` = regels boven de zin (Omzetten: *Zet om: …*). Bij *je* in
  de passé composé neemt het gat je mee (`je_mee`, zoals F3: *j'ai joué*), anders verklapt *j'* avoir. Overal in Frans is de spelling van 1990 ook juist (*diner*, *aout*, *s'il te plait*; `accenten.gelijk`).
- **Voornaamwoorden** (0.70, `kern/frans/voornaamwoorden.py`): zes onderwerpen op het kaartjesraamwerk
  (`FransKaartjes`), elk met een eigen lijst in `inhoud/frans/` (onderwerp, beklemtoond, bezittelijk, aanwijzend,
  vragend, lijdend), gemaakt met een script uit de woordenlijst: het lidwoord tussen haakjes komt uit de lijst. Altijd
  kiezen; elke foute keuze heeft een denkfout. `Kaartjes.voor_niveau(k, p)` (nieuw) laat een onderwerp een kaartje per
  niveau aanpassen: Quel krijgt vanaf het 6de ook quels en quelles als keuze (met `diagnose_extra`).
- **Zinnen en vragen** (0.71, `kern/frans/zinnen.py`): vijf onderwerpen op het kaartjesraamwerk, elk met een eigen
  lijst in `inhoud/frans/` (bouwen, ontkennen, vragen, antwoorden, verbinden). Zinnen maken is de vorm `orden`
  (de stukken in een kolom, zoals Zin bouwen in Taal); `Bouwen.diagnose_extra` herkent pas op de verkeerde plaats en
  est-ce que met een omgekeerde volgorde. De rest is kiezen; een gesprekje zet de laatste beurten in `tekst` (de
  regels boven de keuzes). De titels verschillen van Taal (*Zinnen maken*, *Et, mais, parce que*): één titel = één
  spiekbrief. `terminal/tekst.melding_regels` laat " Probeer nog eens." weg als een melding anders niet past.
- **Lezen en vertalen** (0.72, `kern/frans/lezen.py`): Korte teksten is een subklasse van `TekstenLezen` (Taal, TB5):
  dezelfde leestekst en "waar staat het?", met eigen denkfouten (`fl_…`), tips en spiekbrief als klasse-attributen
  (`DENKFOUT_TEKST`, `TIPS`, `KOP`, `SPIEKBRIEF`, `ZIN_FOUT`); de teksten in `inhoud/frans/teksten.json`. Naar het
  Nederlands, Naar het Frans en Raad het woord zijn kaartjes; typen heeft een lijst van juiste vormen (de komma mag
  weg), `NaarFrans.diagnose_extra` herkent dezelfde woorden in een andere volgorde. De kern zet
  `data["zin_typen"]`: het scherm geeft dan een breed antwoordvak (`terminal/werkwijze.vak_lengte`). De uitleg van
  bestaande Frans-denkfouten wordt geleend, niet gekopieerd. De uitleg toont hoogstens `NaarFrans.OOK_GOED_MAX` (2)
  andere juiste vormen (0.77); een vorm die alleen een komma verschilt, telt niet als andere vorm.
- **ASCII en Frans** (0.77, #177): de hint onder het vak komt uit `kern/werkwijze.hint_voor` (in ASCII
  `FRANS_HINT`, zonder `SNELCODES`, want accenten tellen er niet); de spiekbrieven laten de snelcodes dan ook weg.
  `terminal/tekst.leesbaar` maakt van œ oe **vóór het meten** (`regels`, de keuzes, de stukken van ordenen, de
  leestekst, de werkwoordzin, het tekstje van Van buiten leren, de uitleg in een menu). Als vangnet schrijft
  `Scherm.put` in ASCII elke œ (ook een gemarkeerde) uit met `tekens.oe_uitschrijven`; de spaties achteraan vangen
  de extra letter op. Nieuwe tekst met œ die afgebroken of gemeten wordt: ook door `leesbaar`.
- **Cultuur** (0.76, `kern/frans/cultuur.py`, `inhoud/frans/cultuur.json`): kaartjes met een `weetje` per kaartje.
  De kern zet `data["bij_juist"]`: de meerkeuze (`terminal/vraag_object.py`) toont het weetje ook na een juist
  antwoord. `leerstof_tijdens_vraag = False` (de Leerstof zou de antwoorden verklappen).
- **Van buiten leren** (0.76, `kern/frans/uit_het_hoofd.py`, `inhoud/frans/van_buiten.json`): een tekstje met één gat
  `[?]`; de stap (hoeveel woorden weg, alleen eerste letters …) volgt uit de leerlijn. Het model `Tekstje`
  (`kern/modellen.py`, getekend in `terminal/modellen.teken_tekstje`) toont geen titel onder 30 rijen, zodat de hint
  in het kleinste venster onder de tekst past; daarom ook `MAX_REGELS = 7`. Een juist antwoord heeft nooit een denkfout. Mijn eigen
  tekst komt uit de instellingen van het kind (`eigen_titel`, `eigen_tekst`; geen migratie) en wordt ingevuld in
  **Ouder/leraar › Eigen inhoud** met `scherm.regels_invoer` (meer regels, plakken mag; te veel regels → een melding). De
  herhaalbak bewaart een vingerafdruk van de tekst: verandert de tekst, dan is het een nieuw gat.
- **Zelf schrijven** (1.23, `kern/taal/zelf_schrijven.py`, `terminal/schermen/schrijven.py`): geen `Onderwerp` uit de kern (er valt niets na te
  kijken), maar een eigen modus (`schrijf`) in het leerplan, zonder opslag-id. De tekst staat in `algemeen` (`schrijven:<kind>:<opdracht>`).
  `Schrijfveld` is het blad (tekst, cursor, regels) zonder curses. Bewaard wordt er in de `finally` van `Schrijven.schrijf` en bij elke stilte
  van 5 seconden. Ouder/leraar leest bij *Teksten* (`ouder.py`); pas dan boekt `lees_na` de punten.
  Uitzetten (1.23.1): `Instellingen.verborgen` is een lijst van menu-ids die `navigatie.zichtbaar` weglaat (menu en Leerstof). Ze werkt voor elk
  onderwerp, maar enkel Zelf schrijven heeft een knop.
- **Gemengd en Door elkaar** (0.76): `Gemengd.vak(vak_id)` mengt alle domeinen van een vak; `Gemengd.domein(id, menu)` onthoudt met `menu` het item waarmee je begon, zodat Verder naar
  "Door elkaar › Alle woorden" terugkeert en niet naar een Gemengd dat niet in het menu staat.
- **`_Meetvlak.maat`** (`terminal/invoer.py`) meet met de echte schermgrootte, zodat een model zijn hoogte juist
  berekent.
- **Invoer `frans_tabel`** (`FransTabelInvoer` in `terminal/invultabel.py`): de invultabel met tekstcellen (het model
  is een `Invultabel` met de 6 personen als koppen), ✔/✘ per cel via `o.cel_juist`, de letterbalk onder de tabel.
- **Leerstof bij taalvakken:** `terminal/taalvakken.py` houdt de leerstof ook dicht als `leerstof_tijdens_vraag` uit
  staat (het rijtje van être verklapt het antwoord).

- **Frans in het Frans** (0.99.9, #180, `werk/afgewerkt/frans/in-het-frans.md`): het niveau dat het kind kiest, bepaalt de
  taal van de opdracht: Makkelijk Nederlands, Normaal Frans (met waar nodig de Nederlandse zin), Moeilijk alles Frans
  (`kern/frans/taalniveau.py`, `taal_van`). Een onderwerp maakt de vraag zoals altijd in het Nederlands en geeft met
  `zet_talen(v, normaal, moeilijk)` de Franse velden mee (`tekst`, `antwoord`, `verwacht_tekst`, `nadruk`, `opties`;
  een str = alleen de tekst; `opties_in` vertaalt keuzes, het nakijken aanvaardt dan ook de Franse keuze). De vaste
  opdrachten staan één keer in `kern/frans/consignes.py` (`fr(id)`, `nl(id)`), met de spiekbrief "Les consignes" die
  `taalniveau.leerstof` onder de Leerstof van elk Frans onderwerp zet. De Oefenaar roept `pas_toe(v, niveau)` in
  `stel_vraag` (bewaart eerst het Nederlands); **F4** (`scherm.TAAL`) of de knop NL/FR roept `wissel` (alleen voor die
  vraag, niet bewaard). Bewaard wordt de tekst van het gekozen niveau (`vaste_tekst`, wat F4 ook toont: op Normaal
  dus de Franse vraag in het rapport); de sleutel en `data` veranderen niet, dus herhaalbak en Fouten opnieuw maken
  dezelfde vraag (opnieuw in de taal van het niveau, geen migratie). Stappen van stap voor stap hebben `Stap.vraag_fr`/`voor_fr`, getoond met `in_taal`.
  `tests/test_frans_in_het_frans.py` bewaakt dat elk onderwerp talen heeft en dat Normaal en Moeilijk geen
  Nederlandse opdrachtwoorden tonen.
- **De hulp in het Frans** (0.99.10, #180): op Moeilijk (`hulp_in_het_frans(v)`: `v.taal == MOEILIJK`, dus F4 zet ze
  terug in het Nederlands) tonen de schermen de tip, de melding, de uitleg, de kop na het nakijken en de titels van
  die vakken in het Frans. De kern blijft Nederlandse tekst teruggeven; de Franse vorm zoekt `frans_van(tekst)`: een
  `Tweetalig` (een str met `.fr`, voor tekst die per vraag gemaakt wordt; `+` houdt beide talen), anders `VERTALING`
  (`consignes.HULP` + `kern/frans/hulp_fr.HULP_FR`: Nederlands → Frans, per vaste tekst), met een symbool vooraan
  (✔ ✘ !), "Tip 1 van 2: " of een vaste staart (" Probeer nog eens.") eraf, en tot slot de patronen van
  `hulp_fr.PATRONEN` (regex → Frans, voor de sjablonen zoals "Met X wordt het ‘…’, niet ‘…’."). De schermen roepen
  `OefenScherm.taal(tekst)` (= `FT.toon(tekst, vraag_nu)`) op de plaats waar ze tekenen en meten (`vraag_object`,
  `vraag_gewoon`, `taalvakken`, `leestekst`, `teken_tipvak`, `teken_uitleg`, het resultaat `fout_regels`); zo werkt
  F4 ook na het nakijken. `zonder_vertaling(regel, nl)` (kaartjes) maakt van "FR = NL" of "FR  (NL)" het Franse deel
  en laat een regel met alleen "(NL)" wegvallen (`WEG`). De spiekbrief blijft Nederlands. Nieuwe hulptekst bij Frans:
  de Franse vorm in `HULP_FR` (of een patroon, of `T.tweetalig`); `test_elke_hulpregel_met_nederlands_heeft_frans` en
  `test_vaste_tips_en_meldingen_hebben_frans` worden rood als ze ontbreekt.
- **Cultuur in het Frans** (0.99.11, #180): elk kaartje van `inhoud/frans/cultuur.json` heeft `vraag_fr`, `uitleg_fr`
  en (als een keuze anders is in het Frans) `keuzes_fr` ({keuze: in het Frans}; een stad die in de vraag in het
  Nederlands gevraagd wordt, blijft). `_Cultuur.frans` geeft op Normaal en Moeilijk de Franse vraag met
  `T.opties_in(v, keuzes_fr)`; `keuzes_fr_normaal: false` houdt de keuzes op Normaal in het Nederlands. Het weetje is
  een `Tweetalig` (dus Frans op Moeilijk). `diagnose` zet een Franse keuze eerst terug naar de Nederlandse (de lijst
  `fout` blijft Nederlands); de denkfoutteksten (`TEKST_FR`) en de tips (`TIPS_FR`) staan via `T.registreer` in
  `VERTALING`. `TestCultuur` (tests/test_frans_in_het_frans.py) bewaakt de velden.
- **Korte teksten in het Frans** (0.99.13, #180): elke vraag in `inhoud/frans/teksten.json` heeft `vraag_fr`,
  `keuzes_fr` (alle keuzes) en `uitleg_fr`. `KorteTeksten.vraag` zet de talen: Normaal = de Franse vraag (de keuzes
  Nederlands), Moeilijk = ook `T.opties_in(v, keuzes_fr)`; "Waar staat het?" krijgt `WAAR_VRAAG_FR`. `diagnose` zet een
  Franse keuze terug naar de Nederlandse, `uitleg` is een `Tweetalig`. De leestips (`LEES_TIPS_FR`) en de tweede tip
  (alinea, lijstje, tabel, tussentitel: `hulp_fr`) staan in `VERTALING`. Raad het woord houdt Nederlandse keuzes (de
  betekenis is de oefening). `TestKorteTeksten` bewaakt de velden; `LATER` in de tests is nu leeg.
- **Woordenschat op Moeilijk** (0.99.14, #180): `Woorden.vraag` vraagt voor `lees_kies` en `schrijf_kies` eerst
  `gat_plan(w)` (waar het woord in `zin_fr` staat, `vol` = met lidwoord in het gat, en `past(x)`: hetzelfde lidwoord
  en geslacht, of één of meer, of dezelfde `soort_woord` = het veld `ws` in `woorden.json`: bn, ww, groet, dag,
  maand, bw_tijd, weer, richting …), dan `gat_woorden` (3 foute woorden uit hetzelfde thema,
  niet boven het niveau, met een andere vorm). Dezelfde woorden gaan naar de gewone vraag (`_vraag(..., andere)`),
  zodat F4 dezelfde keuzes in het Nederlands toont; `gat()` zet de Moeilijk-vorm: de zin met `GAT` en `(nz)` als
  aanwijzing (de ontwikkelaar, 16/12) en `T.opties_in` naar `gat_vorm(x)`. `diagnose` herkent een Franse gat-keuze
  (`ander_gat`); `tips` geeft op Moeilijk `TIPS["gat"]`. `TestWoordenschatGat` bewaakt het.
- **Moeilijk = 100 % Frans, ook buiten de vraag** (0.99.14): `T.met_vertaling(v)` beslist of een Nederlandse zin
  onder een Franse zin staat (Être en avoir: niet op Moeilijk tot F4). De schakelaar zet naast `VELDEN` ook de
  lijstvelden van het model om (`MODEL_VELDEN`: `opties`, `boven`): zo wordt "Jij:" in een gesprekje "Toi:".
## Werkwoordspelling
- **Werkwoordspelling** (0.26, T3):
  - `inhoud/taal/werkwoorden.json`: de werkwoorden met elke vorm uitgeschreven (stam, tt = [ik, jij, hij, meervoud],
    vt, vd, hulp, `vt_soort`/`vd_soort` zwak of sterk, `ge`, `niveau` 1–3, `rest` = wat na het werkwoord kan staan,
    `o` = eigen onderwerpen, `ook` = ik-vormen die ook goed zijn). `tests/test_taal_werkwoorden.py` rekent elke
    zwakke vorm na met de regels (`regel_tt`, `regel_vt`, `regel_vd`): een tikfout in de lijst wordt rood;
  - `kern/taal/werkwoorden.py`: de zin met een gat (`WwZin`, `maak_zin`: onderwerp eerst, een tijdwoord eerst, of
    een vraag; geen zij/ze, want dat kan één of meer zijn), het denkschema als data (`stappen` → `Stap`: een keuze
    of een woord typen, de laatste stap is altijd de vorm), `nakijken`, de denkfouten (`ws_…`), de uitleg en de
    spiekbrieven (`KOP` per stap). Eén `Onderwerp` per menu-item (`Werkwoordspelling` met `vorm` en `past`); het
    groepje voor herhaling is "persoon/stamsoort" (bv. `jij_inv/d`); de leerlijn kiest `niveaus`, `stammen`
    (gewoon, d, t, vz), `personen`, `patronen` en `stap_voor_stap`;
  - `terminal/werkwoord.py`: het invoer-object `"werkwoord"` (speelt de stappen: cijfer, ↑↓ + Enter of een klik;
    Tab = meteen typen; 't kofschip met de letter die oplicht; een eigen tweede kans die `Hulp.tweede_kans` volgt).
    Het antwoord van de vraag is de getypte vorm; een fout in een stap ervoor telt als "met een tweede kans";
  - 0.26.1: `VerledenTijdSterk` (geen regel: `rijtje`, de stappen zijn "één of meer" en de vorm; het groepje voor
    herhaling is het werkwoord, bv. `ev/lopen`) en `VoltooidDeelwoord` (`vorm = "vd"`: het gat staat achteraan, na
    heeft of is; zwak = stam → 't kofschip (t of d) → vorm, sterk = meteen typen; de leerlijn heeft `sterk` = de
    niveaus van de sterke werkwoorden en `zonder_ge`). `sterk(zin)` zegt of de gevraagde vorm een sterke vorm is.
    Tegenwoordige tijd op Heel moeilijk (`homofoon` in de leerlijn m1): `homofoon(w)` = verhuist/verhuisd; dan
    vraagt dat onderwerp ook zinnen met `vorm = "vd"`. Een kopje dat niet op de spiekbrief van het onderwerp staat,
    wordt `kop_anders`. Wat na het werkwoord staat (`rest`) mag geen deel van een scheidbaar werkwoord zijn
    ("de deur open" → opengehouden): een test bewaakt dat;
  - 0.26.2: `ZetInDeVerledenTijd` (`omzetten = True`): de `WwZin` heeft dan `omzetten`, `bron` (de zin in de
    tegenwoordige tijd, zonder tijdwoord dat maar in één tijd past: `BEGIN`) en `pv_plek`. De stappen: "pv" (soort
    `"woord"`: een woord aanduiden in de zin), "soort" (zwak of sterk) en de vorm. `lijst_voor` kiest eerst zwak of
    sterk (even vaak); het groepje is `zwak/stamsoort` of `sterk/werkwoord`. Vraag toont de bron
    (`teken_vak`, de gevonden pv in de rol `z_pv`) en eronder de zin van toen met het vak.


## Schermen met vakken (schermen 1.0: werk/afgewerkt/schermen.md)
- **Eén Oefenaar** (0.40.0, werk/afgewerkt/oude-schermen-weg.md): `terminal/oefenaar.Oefenaar` = de loop (niveau, reeks,
  rapport, herhaalbak, punten) + drie mengklassen die tekenen: `oefenscherm.OefenScherm` (gewone vragen, het rooster,
  de invoer-objecten, het eigen scherm van Eenheden en de tabel), `vraagstukvakken.VraagstukVakken` (vraagstukken) en
  `taalvakken.TaalVakken` (Zinsdelen, Werkwoordspelling). Sinds 0.43.3 is `OefenScherm` opgesplitst per taak:
  `oefenscherm.py` houdt wat alle vragen delen (de reeks, Tip, Spiekbrief, maatje, de uitleg), `vraag_gewoon.GewoneVraag`
  de vraag met een gewoon antwoordvak en `vraag_object.ObjectVraag` de invoer-objecten. De Speurneus staat in
  `speurneus.py`, Schatten en controleren in `schatten.py` (elk met een eigen `INVOER`, samengevoegd in
  `werkwijze.INVOER`); `vraagstuk.py` houdt Oplossen. De vaste waarden van de werkwijze (`INVOER`, `HINTS`,
  `GEEN_TWEEDE_KANS`, het klad, `LOF` …) staan in `terminal/werkwijze.py`. Elk menu, Herhalen en Gemengd oefenen
  maken gewoon een `Oefenaar`; Eenheden omzetten een `schermen/eenheden.MatenOefenaar` (een Oefenaar).
  De oude schermen (zonder vakken) zijn weg sinds 0.39.1; `Instellingen.nieuwe_schermen` (0.37) blijft in de JSON
  van een kind staan (niets wissen), maar niemand kijkt er nog naar. Wat de oude schermen bewaarden, is vastgelegd in
  `tests/vast/bewaard_vroeger.json`; `zoals_vroeger` (`tests/test_oefenscherm.py`) bewaakt dat de vakken hetzelfde
  bewaren. Met `soorten` (Gemengd) zet `Oefenaar.speel` `toon_soort`: dan staat "thema · onderwerp" rechts in de rand
  van Vraag (`vraag_titel`, als het past), want de broodkruimel is voor elke vraag dezelfde.
- Een vraagstuk (Oplossen, `v.invoer == "vraagstuk"`): `Oefenaar._stel_vraagstuk` (mengklasse
  `terminal/vraagstukvakken.VraagstukVakken`). Het object (`vraagstuk.VraagstukInvoer`) krijgt `vakken = True`: Tab =
  het klad en terug (`van`), ↑↓ = een andere stap (`toets_vakken`), Shift-Tab niets; zonder `vakken` alles zoals
  vroeger. Het object tekent in losse stukken (`teken_tekst` met de rol `vraagzin`, `teken_lees`, `teken_plan`,
  `teken_controle`, `teken_samenvatting`, `stappen_regels`). De indeling: `oefenscherm(..., klad=True, vraag_b=VRAAG_B)` (een klad-kolom als het verhaal
  ongebroken past), anders het klad onder Vraag in elke stap (`KLAD_ONDER_B`, sinds 0.44.1) met Tip ernaast; de
  rechterkolom = het maatje (`MAATJE_H`) en daaronder Stappen. De melding (`obj.melding`) staat helemaal onderaan in
  het vak Klad (`klad_melding`, #102), niet in Vraag; in Vraag blijft alleen de hint. De teksten van de hint per stap staan in
  `kern/werkwijze.VRAAGSTUK_HINTS`; ze krijgen hoogstens `HINT_KLEIN_MAX` (3) regels, de melding `MELDING_KLEIN_MAX` (2). De Speurneus en Schatten (geen
  klad) houden hun melding in Vraag. Nakijken en bewaren: zoals vroeger (`tests/test_oefenscherm.TestVraagstuk` vergelijkt de bewaarde
  antwoorden). Zonder hulp (een examen):
  `uitwerking = False` en `tweede_kans = False` op het object (de Oefenaar zet ze).
  Speurneus (`"speur"`, `SpeurInvoer`) en Schatten en controleren (`"keuze"`, `KeuzeInvoer`) gaan door dezelfde lus
  (`INVOER[v.invoer]`) en worden getekend door `teken_keuzevraag`: het verhaal en `vak_regels` in Vraag, Stappen alleen
  bij de Speurneus (`SpeurInvoer.stappen_regels`; een klik op stap 1 = de actie `("terug",)` = Backspace), zonder
  Stappen krijgt het maatje de hele kolom (`vraagstuk_indeling(klad=False, stappen=...)`). Tip en de uitleg na het
  nakijken zijn op elk vraagscherm zo hoog als hun tekst (`indeling.verdeel`, 1.58.1); de spiekbrief krijgt de rest, en wijkt als ze niet samen passen.
  Zinsdelen (`"zinsdelen"`, `ZinsdelenInvoer`, fase 6a) gaat door dezelfde lus (de Oefenaar zet `tweede_kans` en
  `spiekbrief_aan` op het object) en wordt getekend door `TaalVakken.teken_taal` (`terminal/taalvakken.py`). Het
  object geeft de stukken: `opdracht_regels`, `teken_zin(..., x0, breed)` (met `breed` breekt de zin af, 3 rijen per
  regel), `stappen_regels` (afgebroken waar het past, anders één regel per
  zinsdeel met …), `tip_aantal` en `spiek_kop` (de open spiekbrief staat bij de stap van nu). Na het nakijken:
  `juiste_kleuren` in Vraag en de uitleg eronder, zo hoog als nodig; de spiekbrief krijgt de rest.
  Werkwoordspelling (`"werkwoord"`, `WerkwoordInvoer`, fase 6b) gaat door dezelfde lus en dezelfde `teken_taal`
  (`TAAL` in `vraagstukvakken.py`). Elk Taal-object geeft dezelfde stukken: `opdracht_regels`, `vak_hoogte` en
  `teken_vak(s, y, x, breed, uitslag, examen)` (het werk in Vraag; met `s = None` alleen meten), `na_regels(examen)`
  (boven de juiste zin na het nakijken: "Jij schreef: ‘…’" en het kopje), `hint_tekst`, `tab_tekst` (de klikbare
  Tab in de rand), `toon_stappen` (meteen typen = geen Stappen), `stappen_regels`, `tip_aantal`, `spiek_kop` en
  `cursor_pos` (het tekstvak). De zin breekt woord per woord af (`WerkwoordInvoer.leg_zin`/`leg`).
- `Oefenaar._stel_gewoon`: de vaste werkwijze en hetzelfde nakijken en bewaren als vroeger
  (`tests/test_oefenscherm.py` bewaakt het klad, de tweede kans, het examen en wat er bewaard wordt).
  Een model (`v.model`, na het nakijken `v.model_na`), aanduiden op de getallenlijn (de zoomstapel en
  `Oefenaar.lijn_toets`) en het digitale klokje staan in het vak Vraag (`vraag_inhoud`); naast een hoog model (meer dan
  `HOOG` rijen) komen het antwoord en de meldingen ernaast. `kies_indeling` meet de inhoud op een `_Meetvlak` en neemt
  de eerste indeling die past: met maatje, zonder maatje; met klad eerst een klad-kolom, dan het klad onder de vraag;
  als het moet zonder lege rij onder de band. De invoer-objecten van `INVOER_VAK` (rooster, staartdeling, breukbalk,
  honderdveld, schatkaart, wijzers) gaan naar `_stel_rooster`: het object krijgt zijn plaats met `plaats(x, breed)`
  (protocol `terminal/invoer.Plaats`), dezelfde tweede kans (behalve `GEEN_TWEEDE_KANS`), de hulp
  van het object in Tip (`teken_tipvak`, ook voor een gewone vraag) en na het nakijken `teken_uitleg`. Een object met
  een eigen scherm (Eenheden: `tabel.TabelInvoer`/`EenheidInvoer`) gaat door `Oefenaar._stel_vraag_scherm`;
  `OefenScherm.teken_scherm` tekent het in het vak Vraag (`plaats(x, breed, y, onder)`: in een vak breekt de tekst af op de breedte en stopt boven de rand). **Rustig** (F3) is `Instellingen.rustig` (per kind, in de JSON: geen migratie). Het plan en de fasen: `werk/afgewerkt/schermen.md`, de inventaris: `werk/afgewerkt/schermen-inventaris.md`.
- **Een kader rond elk ander scherm** (1.15.0, #95): `Scherm.nieuw` tekent een vak van rij 1 tot h - 2 met de naam van het
  scherm in de rand; de tekst staat in de rijen 2 tot h - 3 en vanaf kolom 4. Bladeren, ▲ ▼ en een korte melding staan in
  de rand (`in_de_rand`). Alleen een scherm met eigen vakken zet het uit (`kader=False`: de oefeningen, het titelscherm en
  het scherm Venster). In de tests geeft `NepScherm` een fout (`DoorDeRand`) zodra een tekst door of tegen de rand loopt.
- `terminal/vak.py`: een vak met een rand en een titel in de rand (zoals btop), een toets in de onderrand (klikbaar),
  een rand in de rol `rand_focus` voor het vak waar het kind typt, en de aanduiding om te bladeren (`blad_rand`, `blad_teken`,
  `blad_stap`). In ASCII-modus worden de randen + - | (`tekens.py`).
- **Kijk en Probeer in de Leerstof** (1.35.0, `werk/leerstof.md`): een onderwerp met `Onderwerp.les` ({soort: (naam, voorbeeld)}) krijgt in het menu
  Leerstof (en met S) een voorbeeld per soort vraag. `kern/les.py` maakt het uit een gewone vraag en haar `oplossing(v)`: regel per regel, met per
  regel één gat (het laatste getal dat er nieuw is). Een sleutel van `les` mag een groepje soorten zijn: *Andere getallen* wisselt ze af.
  `Onderwerp.les_uitleg` geeft de uitleg per regel. `Regel.hint` staat er bij *Probeer* vóór het juiste getal en verklapt niets; daarna komt
  `Regel.uitleg`. `Invullen` kijkt na, en zet een ? in een latere regel voor een getal dat het kind nog zoekt (`rond_gat`). `terminal/schermen/les.py` tekent. Geen `Sessie`: het is geen oefening, er
  wordt niets bewaard. `curriculum.Onderwerp.leerstof(app, kr)` opent de les of het blad; ze geeft True als het kind wil oefenen, en wie ze opende,
  start dan de reeks. Een onderwerp erbij = `les` invullen; elke soort moet een `oplossing` hebben (`tests/test_les.py`).
- **Eigen regels bij rekenen** (1.63.0, `kern/wiskunde/les_regels.py`): is een uitwerking geen ketting van sommen (afronden, vergelijken), dan geeft een functie per
  onderwerp de regels, met `_` op de plaats van het gat. Een onderwerp doet mee met de mengklasse `MetRegels`, `les`, `steun` en een regel in `REGELS`.
  Een regel met een gat komt van `les.met_gat` (de `_` is het gat) of `les.met_keuze`. Sinds 1.64.0 ook `les_getallen.py` en `les_bewerkingen.py`;
  `Onderwerp.les_parameters` maakt de getallen van een voorbeeld kleiner, `Onderwerp.les_vorm` zegt wat het voorbeeld naast een vraag met die vraag deelt.
- **Kijk en Probeer bij regels** (1.62.0, Spelling): met `les_met_regels = True` geeft het onderwerp zelf de regels van het voorbeeld (`les_regels(v, p)`): een gewone
  `Regel`, een `Keuzeregel` (het kind kiest uit een lijst eronder) of een `Woordregel` (het typt een woord; dan zijn K, N, O en P letters). Bij *Probeer* komen de
  regels vanaf het tweede woord door elkaar (`voorbeeld(door_elkaar=True)`). Een voorbeeld achteraan op dezelfde regel van het blad valt weg met
  `les.zonder_voorbeelden`; is het blad een tabel, dan geeft het onderwerp zelf een kort blad (`Onderwerp.blad_kort`). `kern/taal/werkwoord_les.py`: de
  stappen van het denkschema als regels. `kern/taal/spelling_les.py`: wat je aan een woord ziet, per regel.
  Kaartjes (Frans, Bijzondere vormen): `kern/kaart_les.py` (`met_les`; `bouw` = een zin stuk voor stuk) met de stappen in `kern/frans/lessen.py` en
  `kern/taal/bijzondere_les.py`. Zinnen (zinsdelen, woordsoorten, een zin bouwen, het Taaldossier, leestekens): `kern/taal/zinnen_les.py`; het
  geheugensteuntje heeft een Franse vorm in `kern/frans/hulp_fr.py`. Beelden en vraagstukken (1.70.0): `kern/beeld_les.py` (`met_beeld`: lessen, steun, regels, beeld
  en kort blad op één plaats) met de stappen in `kern/wiskunde/les_data.py`, `les_klok.py`, `les_beeld.py` en `les_vraagstukken.py`. Het beeld is het model
  van de vraag zelf (`Voorbeeld.beeld`: tijdens, en op het einde); geen regels = een ander voorbeeld. Een les zonder eigen plaats in het menu staat in
  `Domein.lessen_erbij`. Leerstof zonder regel (1.71.0): `kern/onthouden_les.py`, een
  rijtje van 4 dingen; bij kaartjes geeft `Kaartjes.les_regel` één ding en `les_past` wat er niet samen mag. Zonder `steun`, dus zonder vervagen.
  Naast een vraag blijft
  het gewone blad staan (`Leerstof.blad`): met voorbeelden, dan zonder, dan het geheugensteuntje, dan dicht. `tests/test_les_regels.py`.
- **Speel in de Leerstof** (1.55.0, sinds 1.57.0 bij elke les): een onderwerp met `Onderwerp.les_speel` geeft per getal dat kan veranderen een `les.Draai`: de waarden, de waarde van nu, en hoe
  je de vraag met een andere waarde maakt. Alleen waarden die uitkomen; past het andere getal er niet meer bij, dan schuift het mee (`les.dichtste`). `Draai.tekst` =
  hoe het in de vraag staat (`9.15 u`, `drievoud`); zo vindt `Spelen` de plaats, en blijven andere getallen (π = 3,14) staan. Een onderwerp maakt zijn vraag in een eigen functie
  (`_som`, `_vraag`, …): `maak_met` kiest de getallen, *Speel* geeft ze zelf. Een voorbeeld met een tekening houdt ze: `draai` slaat over wat er niet in past. `les.Spelen`
  maakt het voorbeeld opnieuw en zegt welke getallen veranderden. De knop `S` staat er alleen waar het kan (`les.speelt`). `Tekening.speel` = welke tekening meeverandert.
- **Tekeningen in Kijk en Probeer** (1.50.0, 1.51.0): `kern/tekeningen/`, een recept per les (`getallen.py`, `delen.py`, `meten.py`, `vormen.py`) op een `Raster`
  van 66 × 14 vakjes (teken, kleurnaam, achtergrond; `basis.py`). `Onderwerp.les_getekend` noemt de soorten en `les_tekening(v)` geeft het recept, of None als
  de getallen er niet in passen of als de tekening het gezochte getal toevallig toont (`Voorbeeld.verklapt`): `les.voorbeeld` zoekt dan andere. Het recept geeft
  ook de uitleg, de hint, het gat per regel (`gaten`) en de bekende denkfout per regel (`denkfouten`, `fout_raster`). Elke soort heeft een eigen teken, niet
  alleen een kleur. `terminal/tekening.py` zet het op het scherm.
  - **Beelden en oplichten:** `film` = een regel met meer beelden. `delen(stap)` koppelt elk getal van de regel aan een deel van de tekening; wat binnen
    `with g.deel("naam")` getekend wordt, hoort bij dat deel. `Voorbeeld.lichten(i, zoek)` zoekt de plaats van elk getal in de regel. `Les.maak_film` speelt
    eerst de beelden (0,9 s) en dan de lichten (0,65 s), telkens als `Les.plaats` verandert; elke toets stopt de film en doet meteen zijn werk. Met de
    instelling *Animaties* uit is er geen film.
  - Een recept erbij: een subklasse van `Tekening` met `voor`, `teken`, `uitleg`, `hint` en `delen`, en `les_getekend` in het onderwerp. `tests/test_tekeningen.py`
    kijkt dan vanzelf na of alles past, niets verklapt en elk getal oplicht.
- **De leerstof naast een vraag vervaagt** (1.39.0; sinds 1.54.0 bij elk onderwerp met `les`; `kern/vervagen.py`): een onderwerp met `Onderwerp.steun` ({soort: het
  geheugensteuntje}, voor elke soort die het maakt; `les_soort` zegt welke soort een vraag is). Per soort vraag 4 stappen: open, met gaten, het steuntje, dicht. Een soort zonder `les` slaat de gaten over. `stand` berekent de stap uit
  de bewaarde antwoorden; er is dus geen eigen opslag. Elk antwoord bewaart in `extra`: `ls_soort`, `ls_stap`, `ls_spiek`, `ls_fout` (de eerste poging was
  fout, zonder hulp). De stap ligt vast als de vraag begint (`Oefenaar.begin_leerstof`), ook in een reeks die weer opengaat (`Lopend.leerstof`).
  `teken_spiek` tekent `Leerstof.regels()`, in hetzelfde vak; past het voorbeeld er niet in, dan staan zijn regels naast elkaar
  (`naast_elkaar`). Een herhaalvraag kan een soort hebben uit een ander leerjaar: het voorbeeld komt dan uit het dichtste (`les.jaar_met`). In een toets is er geen leerstof (`Hulp.spiekbrief`). `Instellingen.leerstof_open` zet het uit
  voor een kind. `tests/test_vervagen.py`.
- **Bladeren** (1.4.2, `werk/afgewerkt/bladeren.md`): wat het kind **leest**, staat op pagina's; een lijst waarin ouder/leraar iets **opzoekt**, scrolt
  (`Scherm.lijst_lezer`), net als een lijst waaruit je kiest. `kern/bladeren.py` verdeelt regels over pagina's: hele stukken (`knippen` zegt per
  regel hoe erg een nieuwe pagina daar is), zo weinig mogelijk pagina's, ongeveer even vol. In een oefening: `OefenScherm.pagina(naam, bladen)`
  kiest de pagina van een vak en `blader(k)` leest de toets; het vak dat eerst getekend wordt, krijgt PgUp en PgDn (na het nakijken de uitleg), elk
  vak heeft klikbare pijlen (`("blad", naam, ±1)`). Bladeren hoort bij de bewaarde toetsen van een lopende reeks. Over het hele scherm:
  `Scherm.lezer`. **De leerstof in een vak** (1.4.3): past ze in hoogstens `SPIEK_BLADEN` pagina's, dan staat ze er helemaal; anders enkel het stuk dat bij
  de vraag hoort (`bladeren.stuk_van`). De hele leerstof blijft op F1. Een leestekst (`leestekst.paginas_van`) heeft op elk scherm dezelfde pagina's: `TEKST_B` breed, hoogstens `PAGINA_H` regels, en
  geen alinea is langer (`tests/test_bladeren.py`).
- `terminal/indeling.py`: welk vak waar staat. Van 120×30 groeien de vakken mee tot 120×40; daarboven (bv. de tty,
  240×67) blijft het blok zo groot en staat het in het midden. Bovenaan de reeks, links Vraag,
  Tip en Spiekbrief (`verdeel`), het klad als kolom (alleen waar er een klad is), rechts het maatje; met het
  klokvenster open blijft de kolom van het maatje leeg. Geen enkel scherm telt zelf kolommen. Ook de vaste maten
  (`HOOG`, `REEKS_H`, `UITLEG_MIN`) en hoeveel regels een melding, hint of kop hoogstens krijgt (`KOP_MAX`,
  `MELDING_MAX`, …) staan hier, elk met een naam.
- `terminal/tekst.py`: tekst afbreken voor een vak (`regels`, `hint_regels` met " · " als breekpunt, `uitleg_regels`);
  elk scherm met vakken gebruikt deze functies.
- Elk invoer-object krijgt een rechthoek (`terminal/invoer.Plaats`): `x0` (de linkerkant; zonder `plaats` de vaste
  kolom van vroeger), `plaats(x, breed)` (in een vak: de stijl van de vakken, tekst voor de rand niet in het vak),
  `breedte()` (gemeten op wat het tekent), `hoogte(nagekeken)` en `randtekst()` (bv. "typrichting ←"). Een object dat
  breder is dan het vak Vraag, krijgt de volle breedte (zonder maatje). Een model (`modellen.teken_model`) krijgt een
  `breedte`.
- De rollen van de vakken: `vraag` (oranje op de band), `band`, `invulcursor` (donkergeel), `rand`, `rand_focus`, in
  elk thema (ook de schermkleuren van de winkel).
- Wat er in Reeks en de kaartjes staat, komt uit de kern als regels met rollen (`kern/overzicht.py`: de reeks,
  vandaag, de herhaalbak, laatst geoefend, fris houden).
- Tests: `tests/test_vakken.py` (de indeling; elk invoer-object en elk model past op 120×30, 120×40 en 240×67).
  Klikken in een test gaat via de zone van een actie: `("klik_op", actie)` in `NepScherm`, niet via (y, x).

## Menu's (Vak › Domein › Onderwerp)
- Alle oefenmenu's komen uit één leerplan: `terminal/curriculum/` (`Vak` › `Domein` › `Onderwerp`, volgorde =
  volgorde in het menu; `wiskunde.py`, `taal.py`, `frans.py`). Een `Onderwerp` heeft `modi` (reeks, vrij,
  60s, 20sommen, tabel: starters uit `curriculum/modi.py`), een `spiek` (`Spiekbrief`, of `None`) en `opslag`: de
  vaardigheid-ids waaronder de antwoorden bewaard worden. **Bewaarde ids nooit hernoemen** (een test bewaakt
  de lijst); de zeven maten delen `wiskunde.eenheden.omzetten` (`GROEPEN`: "Maten" in het rapport).
- Een nieuw vak = een bestand in `curriculum/` en een plaats in `VAKKEN`; het verschijnt dan vanzelf in het
  hoofdmenu, de Spiekbrieven, het rapport (per vak › domein) en de CSV (kolommen vak en domein). Elke vaardigheid
  uit de kern moet in het leerplan staan, anders wordt `tests/test_menu_architecture.py` rood.
- Navigatie in `terminal/navigatie.py`: hoofdmenu › vak › domein › onderwerp, met toetsen per onderwerp via
  `Scherm.menu(..., toetsen=...)`: **Enter** (of het cijfer, of een klik) = reeks, anders 60 s, anders 20 sommen;
  **V** vrij, **S** spiekbrief, **T** 60 s (alleen als de timer zichtbaar is), **Z** 20 sommen, **H** tabel-oefening;
  ook als kleine letter; een letter die niet geldt, doet niets. De voetregel toont alleen de toetsen van het
  gemarkeerde onderwerp en is klikbaar. Na een oefening of spiekbrief sta je terug op hetzelfde onderwerp.
- **Nog niet geleerd** (1.24.0, `kern/niet_geleerd.py`): `Instellingen.niet_geleerd` = {menu-id van een onderwerp: dag}. Alles wat het programma
  uit zichzelf voorstelt, neemt zijn thema's van `App.geleerd()` en niet van `curriculum.gemengd_themas()`; de herhaalvragen slaan
  `App.niet_geleerd()` over. Het menu blijft open (`navigatie.intussen_geleerd` vraagt of het intussen geleerd is).
  In een oefening (1.25.0, `terminal/nog_niet.py`): F5 of de knop, voor het onderwerp van de vraag van nu (`App.onderwerp_van`; bij de maten zegt de
  eenheid welk). Er wordt niets nagekeken of bewaard. Een oefening over één onderwerp stopt met de pot (`na_nog_niet`: leerstof, een reeks op
  Makkelijk, het menu); Gemengd en de herhaalvragen gaan verder zonder dat onderwerp (`Lopend.schrap`, geen volle reeks meer dus geen bonus).
  Het vangnet (`is_nieuw_en_fout`) en de vraag na 4 weken (`te_vragen`) beslist de kern.
- Hoogstens **10 items per menu** (cijfertoetsen 1–9 en 0; test). Het hoofdmenu (0.23, de ontwikkelaar) staat in groepen
  met kopjes (`Scherm.menu(koppen=, grijs=)`): OEFENEN (▶ Verder, ★ Voor jou, Herhalen; 1.2.0) · VAKKEN (Wiskunde, Taal, Frans (0.66); grijs wat
  `CU.BINNENKORT` is; Leerstof = de spiekbrieven, met eerst "Welk vak?" als meer vakken spiekbrieven hebben) · JIJ
  (Mijn avatar, Winkel) · Stoppen (toets 0): 10 keuzes, het menu is vol. Vóór er meer bijkomt (Examens, Avontuur) eerst
  met de ontwikkelaar een oplossing kiezen. Onderaan staat de uitleg over F12 (geen keuze). In een groot venster staan
  de keuzes om de andere rij.
  Voor jou (`App.voor_jou_keuzes`): de korte check, de domeinen (`kern/voor_jou.py`), de uitdaging, de instaptoets,
  *Wat vind je moeilijk?* en *Wat heb je nog niet geleerd?*. Verder stelt zelf niets voor: het gaat verder (eerst in
  een reeks die nog niet af is, `schermen/reeksen.py`; wachten er meer, dan een lijst).
  F12 (`App.melden`): eerst een soort (`feedback.SOORTEN`; de ids staan in de opslag), dan een tekst die leeg mag zijn.
  Bij *Er klopt iets niet* toont het de stappen van de kern, **alleen na het nakijken** (anders verklapt F12 het antwoord);
  bewaard worden ze altijd. De tekst komt uit `Scherm.regels_invoer` (6 regels, `feedback.TEKSTREGELS`) en houdt haar regels.
  Vóór het berichtvak opent, neemt `Scherm.scherm_beeld` elk teken met zijn kleur over: `context["beeld"]`, stukken
  `[tekst, tekstkleur, achtergrond, vlaggen]`. Ouder/leraar › Opmerkingen › V maakt er een zip van (`papier/meldingpakje.py`; de
  tekening is `papier/schermbeeld.py`, dezelfde als voor de handleiding). Namen gaan er nooit in mee: `zonder_namen`.
  Verder: een reeks die tot het resultaat komt, is "af" (`App.oefening_af`); dan stelt Verder eerst herhalen voor.
  Herhalen is een menu (0.24): Mijn herhaalvragen (`App.herhaalvragen`) en Gemengd oefenen (`schermen/gemengd.py`).
- Spiekbrieven met dezelfde titel binnen een domein worden één keer getoond, dus dezelfde titel = dezelfde
  spiekbrief (test).
- Instellingen: het kind kiest in Mijn avatar › **Schermkleuren** (L); de rest staat per kind bij de ouder
  (Ouder/leraar › Kinderen › kind › **Weergave**). Er is geen menu Opties meer.
- Over de indeling van de menu's beslist de ontwikkelaar: eerst een voorstel, dan bouwen.

## CI: vier niveaus (werk/afgewerkt/ci-niveaus.md)
`tests/ci_niveau.py` kiest bij elke pull request, en na het samenvoegen op `main`, hoeveel er getest wordt. Het hoogste
niveau van alle veranderde bestanden telt:

| Niveau | Door | Wat draait |
|---|---|---|
| Geen | `werk/` | alleen de keuze |
| Documenten | `docs/`, README, CHANGELOG, CLAUDE.md, LICENSE | `test_handleiding`, `test_release_notes`, de releasetekst |
| Normaal | al de rest | de volledige suite op 4 combinaties, en de Windows-build |
| Maximum | `ALTIJD_MAXIMUM` (opslag, wachtwoord, licentie, starten, CI, `tools/`), 20 of meer programmabestanden, een uitgave | Normaal, de suite ook in de Windows-build, en de lange aapjestest |

- Bij twijfel hoger. Met de hand alleen hoger: het label `ci-maximum` op de pull request.
- **CI klaar** is de enige controle die telt om samen te voegen: groen als alles van het niveau echt draaide en slaagde.
- Leest een nieuwe test een document of een bestand in `werk/`? Pas dan het niveau in `ci_niveau.py` aan. Een nieuw
  bestand met gegevens, een wachtwoord of een sleutel hoort in `ALTIJD_MAXIMUM`.
- Workflows: `tests.yml` (de niveaus), `windows-bouwen.yml` (de Windows-versie bouwen, en de zip voor Linux met `tools/linux_zip.py`), `windows-release.yml` (de nieuwste
  tag: Maximum op die versie, dan pas de release; een oudere tag van dezelfde reeks slaat hij over).
