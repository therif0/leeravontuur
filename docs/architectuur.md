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
- `leeravontuur/terminal/` = alleen weergave en invoer (curses).
  - Kleuren uitsluitend via rollen uit `terminal/thema.py`. Geen `color_pair`/`COLOR_` elders
    (een test bewaakt dit). Juist/fout krijgt altijd ook een symbool (✔ ✘ !), want er is een
    kleurenblind-thema.
  - Elk klikbaar element registreert een klikzone (`scherm.zones.voeg`) met dezelfde actie als de toets.
    Muis en toetsenbord delen zo één codepad.
  - Speciale tekens worden in ASCII-modus 1-op-1 vervangen (`terminal/tekens.py`); voeg nieuwe tekens daar toe
    (een test controleert elk teken in de code en de inhoud; letters met een accent worden de gewone letter).
  - Een teken dat moet opvallen in een tekst uit de kern (bv. welke 2 bedoeld is in "Hoeveel is de 2 waard in
    2 309 540,527?", #75): de kern zet de plaats in `Vraag.nadruk` (geen kleur); het scherm tekent
    `tekens.markeer(v.tekst, v.nadruk)` en `Scherm.put` zet dat teken omgekeerd (de rol eromheen met `A_REVERSE`
    omgedraaid, dus ook zonder kleur en op de band). De tekst blijft even lang: afbreken, lucht en afknippen werken.
  - Alles moet passen in 80×24.
  - De kleinste en de beste maat (80×24 en 120×40) staan op één plaats: `kern/schermmaat.py` (`MINIMUM`, `BESTE`);
    `terminal/indeling.py` (`MIN_B`, `GRENS_B` …) en `terminal/scherm.py` nemen ze over. Bij het opstarten, vóór het
    titelscherm en alleen onder 120×40, toont `App.venster_maat` het scherm **Venster** met de teksten van
    `schermmaat.regels(b, h)` (live bij KEY_RESIZE; Enter = verder, Esc = stoppen). Niet bij "Stoppen op slot" (meteen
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
    een beschadigd bestand wordt automatisch hersteld uit de nieuwste goede kopie.
  - `Onderwerp.maak` gebruikt `jaar_voor` (nooit parameters `None`); `maak_herhaling` mag nooit crashen.
    `onderwerp_van_sleutel` moet elke eigen sleutel aankunnen (let op ':' in de sleutel).
  - Toetsen: getypte tekens met een code van een curses-toets (257–511, bv. œ) komen als `("teken", ch)`.
    Gebruik `scherm.teken_van(k)` om een getypt teken te krijgen, nooit `chr(k)` op een toetscode.
  - Vangnet: een fout in een scherm → `App.oeps` (fouten.log via `kern/foutlog.py`, terug naar het hoofdmenu).
    `--debug` of `LEERAVONTUUR_DEBUG=1` zet het vangnet uit. Slotbestand tegen twee keer openen: `kern/slot.py`.
  - `tests/test_stabiliteit.py` (elke generator × elk leerjaar, herhaling over leerjaren, databank, vangnet en de
    aapjestest) moet groen blijven. Langer zoeken: `LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=40` en
    `LEERAVONTUUR_AAP_RONDES=15`.
- Instellingen staan per kind in de databank. Startargumenten (`--kleurenblind` …) gelden voor die sessie
  en worden niet bewaard (`App.voorrang`).
- Tijd altijd via `kern/klok.py` (tests zetten de klok vast).
- Avatar: pixel-art als data in `inhoud/avatar/onderdelen.json`, samengesteld door `kern/avatar.py` (raster van
  '#rrggbb'/None), getekend door `terminal/avatar.py` (▀-halfblokken; kleurparen via `thema.pixel`).
  Het oefenmaatje (`terminal/maatje.py`) gebruikt de pixel-avatar waar plaats is, anders een tekstgezichtje.
  De optionele lagen gezicht, kleding, handvoorwerp en aura staan ook in avatarconfiguratie en outfits; oude
  configuraties krijgen voor nieuwe lagen automatisch `None`, zonder databankmigratie.
  Nieuwe onderdelen: tests controleren het raster, het gezicht, de ankers en combinaties van de lagen.

## De vaste werkwijze
- **Spiekbrief = Leerstof** (de vader, 3/12/2026; in het programma sinds 0.35.1): het kind en de ouder lezen overal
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
- **Eén vraag-lus** (0.43.2): elke soort vraag loopt door `Oefenaar.vraag_lus` (tekenen, de knoppen na het
  nakijken, Esc, de spiekbrief scrollen) en bewaart met `Oefenaar.bewaar_antwoord` (de punten, het maatje);
  `zonder_uitslag` en `zonder_f1` zijn de regels van een examen. Per soort (`_stel_gewoon`, `_stel_rooster`,
  `_stel_vraagstuk`, `_stel_vraag_scherm`) verschillen alleen de knoppen, het tekenen en wat een toets doet. Een
  nieuwe soort vraag maakt geen eigen lus.
- **Teksten voor het kind** staan in de kern: `kern/werkwijze.py` (lof, de hint per soort invoer, onleesbaar, de
  tweede kans, de koppen na het nakijken, `tip_titel` "Tip 2 van 3"), de tips van een vraagstuk in
  `kern/wiskunde/vraagstukken.py` (`tip`, `speur_vraag`). Een test (`TestTekstenInDeKern`) kijkt na dat de terminal
  geen eigen kopie heeft. Een melding en de hint eronder tekent elk scherm met `vak.melding_hint`.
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
  `"balk"` (arceren op de breukbalk) en `"veld"` (kleuren in het honderdveld), beide in `terminal/balk.py`. Nakijken gaat via `Onderwerp.nakijken` (standaard
  `==`; een breuk telt op zijn waarde, behalve als `data["vereenvoudigd"]` de eenvoudigste vorm eist).
  `Vraag.model_na` wordt pas na het nakijken getoond (uitleg die het antwoord verklapt). Modellen worden getekend
  via `terminal/modellen.teken_model`; is een model hoger dan 7 rijen, dan komt de feedback ernaast (een
  invoer-object vraagt dat met het attribuut `naast = (rij, kolom)`).

## Vraagstukken
- **Vraagstukken** (`kern/wiskunde/vraagstukken.py`): een verhaalmachine = rekenstructuur (Python: getallen en
  stappen als `Rekenstap`) × wereld (`inhoud/vraagstukken/werelden.json`) × verwoording (`zinnen.json`, sjablonen
  van `kern/verhaal.py`). De foute paden (denkfouten) volgen automatisch uit de stappen; het klad leest
  `kern/klad.py`. Het onderwerp (voor herhaling) is de structuur, zodat herhalen een andere wereld geeft. `Verhaal.soort`
  (`getal`, `klok`, `duur`) zegt hoe het antwoord gelezen wordt; tijd rekent in minuten, en het klad kent
  tijdstippen (`9.45 u`, `9:45`). Invoer
  `"vraagstuk"` = `terminal/vraagstuk.py` (4 stappen). Haakjes in de Oefenaar voor zo'n invoer-object:
  `geen_tweede_kans` (het object kijkt zelf na), `vraag_is_zin` (geen " ?" in het rapport), `extra` (bewaard bij het
  antwoord en gebruikt voor de punten) en `uitleg_na`. `tests/test_vraagstukken.py` maakt elke structuur in elk leerjaar en kijkt na
  dat het verhaal klopt, past (4 × 56 tekens) en mooi uitkomt. De Speurneus (invoer `"speur"`, model `Speur`)
  maakt van een fout pad (of een rekenfout) het klad van een ander kind; Schatten (invoer `"keuze"`, model
  `Keuze`) gebruikt de controle-regel van het vraagstuk. Beide bouwen op `VRAAGSTUKKEN.maak_met`.

## Punten, wachtwoorden, rapporten en het slot
- Punten: regels in `kern/punten.py`; een `Sessie` kent de punten per antwoord toe; elk punt staat in het logboek.
- Wachtwoorden en pincodes alleen via `kern/wachtwoord.py` (pbkdf2, formaat met methode en iteraties).
  Rapporten en export zitten in `kern/rapporten.py` (geeft regels met rollen terug; ook het logboek:
  `antwoorden_lijst`, `punten_regels`, `zet_in_herhaalbak` voor Ouders › Antwoorden, #24); het ouderdeel in
  `terminal/schermen/ouder.py` zet `Scherm.slot` (vergrendelen na inactiviteit).
- **Een datum kiezen** (0.45.0, #105): `kern/datumveld.py` (`DatumVeld`: de cijfers in het patroon `../../....`, de
  cursor, `datum()`, een dag/week/maand verder, `kalender_plekken`, de teksten) en het scherm
  `terminal/schermen/datumkeuze.kies_datum` (het vak, de kalender met de geoefende dagen in de rol `goedvak`, de
  gekozen dag tussen haakjes, een klikzone per dag). Gebruikt in Ouders › Rapporten › Zelf kiezen.
- **Stoppen op slot** (0.23.2, `kern/stopslot.py`): per kind `Instellingen.stoppen_slot`, open te maken met de
  ouderpin (`Opslag.ouder_pin`, 4 cijfers). Zonder ouderpin geldt geen slot (niemand zit vast). `App.start` gaat dan
  meteen naar `vergrendeld_kind` (geen titelscherm, geen "Wie ben jij?"), Esc/Stoppen in het hoofdmenu =
  `App.slotscherm` (Esc of 3× fout = terug), en `zonder_onderbreken` negeert Ctrl-C (ook Ctrl-\ en Ctrl-Z) zolang
  dat kind actief is. Openen: de pin, of `--ouder` › Kinderen › kind › Stoppen op slot.

## Licenties (0.29, werk/licentie.md)
- `kern/licentie.py`: een tijdslicentie per klant (`LA1-…`, JSON + Ed25519-handtekening, `kern/ed25519.py` in zuiver
  Python). `controleer` geeft altijd een `Licentie` (geldig, reden …), nooit een fout. `status(opslag)` gebruikt de
  bewaarde sleutel (`opslag.algemeen("licentie")`) en de laatst geziene datum (de klok terugzetten helpt niet).
- De schakelaar `licentie.ACTIEF` staat uit (alles open); `LEERAVONTUUR_LICENTIE=1` zet hem aan om te testen. Zonder
  geldige licentie = demo; wat de demo toelaat, staat in het leerplan en de schermen, niet in de kern.
- Sleutels maken: `tools/licentie_maken.py`, alleen bij Solve It Now. De geheime sleutel staat buiten de repo
  (`*.key` in `.gitignore`, het script weigert een pad in de repo); het programma kent alleen `PUBLIEKE_SLEUTEL`.
  Er is bewust geen omgevingsvariabele om een andere publieke sleutel te zetten (dan kan iedereen zelf sleutels maken).
- De demo (0.29.1): `Domein.demo` in het leerplan zegt wat open is (`CU.demo_ids()`); `App.demo`, `App.lic` en
  `App.aan_de_beurt()` (herhaalvragen alleen van open onderwerpen); `navigatie.dicht()` zet dichte domeinen grijs (ook in
  Leerstof) en `navigatie.start` weigert ze; Verder valt terug op kiezen; "Wie ben jij?" laat één kind kiezen
  (`kinderen.grijs_kinderen`, ook de grens van een licentie voor n kinderen); het ouderdeel toont alleen Licentie.
  De controle gebeurt in menu's en bij het starten, nooit midden in een oefening; niets wordt gewist.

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
  - **een examen bouwen** = de ouder kiest thema's/onderwerpen en het aantal, een `Reeksplan` met `Hulp.EXAMEN`,
    dezelfde speler, en de `Uitslag` bewaren (dan pas een migratie). "Fris houden" (`herhaling.FRIS_HOUDEN`, na
    `FRIS_DAGEN`) staat ook in het rapport.

## Taal
- Een object met eigen stappen (Zinsdelen, Werkwoordspelling, later Woordsoorten) erft van
  `terminal/stappenhulp.StappenHulp` (tips per stap, spiekbrief, de schakelaars van de `Hulp`).
- **Taal** (0.25, het plan in `docs/taal.md`; de vader: thuis het katholieke leerplan):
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
  het tekstvak (geen eigen scherm). Elke lijst voor het kind wordt nagekeken door een reviewer-agent (werk/autonoom.md).

## Frans (0.66, werk/frans/README.md)
- **Kern:** `kern/frans/`. `accenten.py` = typen en nakijken: snelcodes (e' → é, e` → è, e^ → ê, c, → ç …),
  `normaal` (kleine letters, ’ → ', œ → oe, geen spatie na l'), het lidwoord (`lidwoord`, `kaal`) en `gelijk(a, b,
  accenten)`. In de ASCII-modus (`SP.ZONDER_TEKENS`) tellen de accenten niet mee. Geen toetsenbord heeft œ:
  `snelcode` roept `oe_woord` op, dat een heel woord uit `OE_WOORDEN` (soeur, coeur, oeuf …) meteen met œ schrijft
  (0.77, de vader); poème of Noël blijven zoals ze zijn, in ASCII gebeurt het niet.
- **Woordenschat** (`kern/frans/woordenschat.py`): één onderwerp per thema (`frans.woordenschat.<thema>`) uit één lijst
  (`inhoud/frans/woorden.json`, gemaakt en nagekeken als tabel, zie werk/frans/woordenschat.md). Elk woord staat in een
  Franse en een Nederlandse zin; `fz`/`nz` = het woord zoals het in de zin staat (ook juist: *mange* = eet), `ook` =
  andere juiste Franse vormen, `apart` = nooit samen als keuze, `fout` = een valse vriend. Vormen: `lees_kies`,
  `lees_typ`, `schrijf_kies`, `schrijf_typ` (de leerlijn kiest ze per niveau). Foute keuzes: hetzelfde thema, dezelfde
  soort (zn of niet), geen gedeelde betekenis; te weinig in het thema (werkwoorden) → uit de andere thema's.
  Herhaalbak per woord (`fr/<id>`). Niveaus: Frans begint in het 5de, dus leerjaar "4" heet "begin Frans, 5de
  leerjaar" (`Onderwerp.jaar_naam`; zonder haakjes, want de kop zet het niveau al tussen haakjes).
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
  `bijvoeglijk`, `structuren`) en Wat hoort er niet bij? (`kern/frans/woordveld.py`). De lijsten in `inhoud/frans/`
  worden gemaakt met een script uit de woordenlijst (het geslacht komt altijd uit de lijst) en met de hand geschreven
  lijsten, en dan nagekeken; ids nooit hernoemen.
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
  de passé composé neemt het gat je mee (`je_mee`, zoals F3: *j'ai joué*), anders verklapt *j'* avoir. `_gelijk` neemt ook de spelling van 1990 aan (*diner*, *î → i*, *û → u*).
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
  op 80×24 onder de tekst past; daarom ook `MAX_REGELS = 7`. Een juist antwoord heeft nooit een denkfout. Mijn eigen
  tekst komt uit de instellingen van het kind (`eigen_titel`, `eigen_tekst`; geen migratie) en wordt ingevuld in
  **Ouders › Eigen inhoud** met `scherm.regels_invoer` (meer regels, plakken mag; te veel regels → een melding). De
  herhaalbak bewaart een vingerafdruk van de tekst: verandert de tekst, dan is het een nieuw gat.
- **Gemengd en Door elkaar** (0.76): `Gemengd.vak(vak_id)` mengt alle domeinen van een vak (in de demo alleen de
  demodomeinen); `Gemengd.domein(id, menu)` onthoudt met `menu` het item waarmee je begon, zodat Verder naar
  "Door elkaar › Alle woorden" terugkeert en niet naar een Gemengd dat niet in het menu staat.
- **`_Meetvlak.maat`** (`terminal/invoer.py`) meet met de echte schermgrootte, zodat een model zijn hoogte juist
  berekent.
- **Invoer `frans_tabel`** (`FransTabelInvoer` in `terminal/invultabel.py`): de invultabel met tekstcellen (het model
  is een `Invultabel` met de 6 personen als koppen), ✔/✘ per cel via `o.cel_juist`, de letterbalk onder de tabel.
- **Leerstof bij taalvakken:** `terminal/taalvakken.py` houdt de leerstof ook dicht als `leerstof_tijdens_vraag` uit
  staat (het rijtje van être verklapt het antwoord).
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
- `leeravontuur/terminal/` = alleen weergave en invoer (curses).
  - Kleuren uitsluitend via rollen uit `terminal/thema.py`. Geen `color_pair`/`COLOR_` elders
    (een test bewaakt dit). Juist/fout krijgt altijd ook een symbool (✔ ✘ !), want er is een
    kleurenblind-thema.
  - Elk klikbaar element registreert een klikzone (`scherm.zones.voeg`) met dezelfde actie als de toets.
    Muis en toetsenbord delen zo één codepad.
  - Speciale tekens worden in ASCII-modus 1-op-1 vervangen (`terminal/tekens.py`); voeg nieuwe tekens daar toe
    (een test controleert elk teken in de code en de inhoud; letters met een accent worden de gewone letter).
  - Een teken dat moet opvallen in een tekst uit de kern (bv. welke 2 bedoeld is in "Hoeveel is de 2 waard in
    2 309 540,527?", #75): de kern zet de plaats in `Vraag.nadruk` (geen kleur); het scherm tekent
    `tekens.markeer(v.tekst, v.nadruk)` en `Scherm.put` zet dat teken omgekeerd (de rol eromheen met `A_REVERSE`
    omgedraaid, dus ook zonder kleur en op de band). De tekst blijft even lang: afbreken, lucht en afknippen werken.
  - Alles moet passen in 80×24.
  - De kleinste en de beste maat (80×24 en 120×40) staan op één plaats: `kern/schermmaat.py` (`MINIMUM`, `BESTE`);
    `terminal/indeling.py` (`MIN_B`, `GRENS_B` …) en `terminal/scherm.py` nemen ze over. Bij het opstarten, vóór het
    titelscherm en alleen onder 120×40, toont `App.venster_maat` het scherm **Venster** met de teksten van
    `schermmaat.regels(b, h)` (live bij KEY_RESIZE; Enter = verder, Esc = stoppen). Niet bij "Stoppen op slot" (meteen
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
    een beschadigd bestand wordt automatisch hersteld uit de nieuwste goede kopie.
  - `Onderwerp.maak` gebruikt `jaar_voor` (nooit parameters `None`); `maak_herhaling` mag nooit crashen.
    `onderwerp_van_sleutel` moet elke eigen sleutel aankunnen (let op ':' in de sleutel).
  - Toetsen: getypte tekens met een code van een curses-toets (257–511, bv. œ) komen als `("teken", ch)`.
    Gebruik `scherm.teken_van(k)` om een getypt teken te krijgen, nooit `chr(k)` op een toetscode.
  - Vangnet: een fout in een scherm → `App.oeps` (fouten.log via `kern/foutlog.py`, terug naar het hoofdmenu).
    `--debug` of `LEERAVONTUUR_DEBUG=1` zet het vangnet uit. Slotbestand tegen twee keer openen: `kern/slot.py`.
  - `tests/test_stabiliteit.py` (elke generator × elk leerjaar, herhaling over leerjaren, databank, vangnet en de
    aapjestest) moet groen blijven. Langer zoeken: `LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=40` en
    `LEERAVONTUUR_AAP_RONDES=15`.
- Instellingen staan per kind in de databank. Startargumenten (`--kleurenblind` …) gelden voor die sessie
  en worden niet bewaard (`App.voorrang`).
- Tijd altijd via `kern/klok.py` (tests zetten de klok vast).
- Avatar: pixel-art als data in `inhoud/avatar/onderdelen.json`, samengesteld door `kern/avatar.py` (raster van
  '#rrggbb'/None), getekend door `terminal/avatar.py` (▀-halfblokken; kleurparen via `thema.pixel`).
  Het oefenmaatje (`terminal/maatje.py`) gebruikt de pixel-avatar waar plaats is, anders een tekstgezichtje.
  De optionele lagen gezicht, kleding, handvoorwerp en aura staan ook in avatarconfiguratie en outfits; oude
  configuraties krijgen voor nieuwe lagen automatisch `None`, zonder databankmigratie.
  Nieuwe onderdelen: tests controleren het raster, het gezicht, de ankers en combinaties van de lagen.

## De vaste werkwijze
- **Spiekbrief = Leerstof** (de vader, 3/12/2026; in het programma sinds 0.35.1): het kind en de ouder lezen overal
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
- **Eén vraag-lus** (0.43.2): elke soort vraag loopt door `Oefenaar.vraag_lus` (tekenen, de knoppen na het
  nakijken, Esc, de spiekbrief scrollen) en bewaart met `Oefenaar.bewaar_antwoord` (de punten, het maatje);
  `zonder_uitslag` en `zonder_f1` zijn de regels van een examen. Per soort (`_stel_gewoon`, `_stel_rooster`,
  `_stel_vraagstuk`, `_stel_vraag_scherm`) verschillen alleen de knoppen, het tekenen en wat een toets doet. Een
  nieuwe soort vraag maakt geen eigen lus.
- **Teksten voor het kind** staan in de kern: `kern/werkwijze.py` (lof, de hint per soort invoer, onleesbaar, de
  tweede kans, de koppen na het nakijken, `tip_titel` "Tip 2 van 3"), de tips van een vraagstuk in
  `kern/wiskunde/vraagstukken.py` (`tip`, `speur_vraag`). Een test (`TestTekstenInDeKern`) kijkt na dat de terminal
  geen eigen kopie heeft. Een melding en de hint eronder tekent elk scherm met `vak.melding_hint`.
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
  `"balk"` (arceren op de breukbalk) en `"veld"` (kleuren in het honderdveld), beide in `terminal/balk.py`. Nakijken gaat via `Onderwerp.nakijken` (standaard
  `==`; een breuk telt op zijn waarde, behalve als `data["vereenvoudigd"]` de eenvoudigste vorm eist).
  `Vraag.model_na` wordt pas na het nakijken getoond (uitleg die het antwoord verklapt). Modellen worden getekend
  via `terminal/modellen.teken_model`; is een model hoger dan 7 rijen, dan komt de feedback ernaast (een
  invoer-object vraagt dat met het attribuut `naast = (rij, kolom)`).

## Vraagstukken
- **Vraagstukken** (`kern/wiskunde/vraagstukken.py`): een verhaalmachine = rekenstructuur (Python: getallen en
  stappen als `Rekenstap`) × wereld (`inhoud/vraagstukken/werelden.json`) × verwoording (`zinnen.json`, sjablonen
  van `kern/verhaal.py`). De foute paden (denkfouten) volgen automatisch uit de stappen; het klad leest
  `kern/klad.py`. Het onderwerp (voor herhaling) is de structuur, zodat herhalen een andere wereld geeft. `Verhaal.soort`
  (`getal`, `klok`, `duur`) zegt hoe het antwoord gelezen wordt; tijd rekent in minuten, en het klad kent
  tijdstippen (`9.45 u`, `9:45`). Invoer
  `"vraagstuk"` = `terminal/vraagstuk.py` (4 stappen). Haakjes in de Oefenaar voor zo'n invoer-object:
  `geen_tweede_kans` (het object kijkt zelf na), `vraag_is_zin` (geen " ?" in het rapport), `extra` (bewaard bij het
  antwoord en gebruikt voor de punten) en `uitleg_na`. `tests/test_vraagstukken.py` maakt elke structuur in elk leerjaar en kijkt na
  dat het verhaal klopt, past (4 × 56 tekens) en mooi uitkomt. De Speurneus (invoer `"speur"`, model `Speur`)
  maakt van een fout pad (of een rekenfout) het klad van een ander kind; Schatten (invoer `"keuze"`, model
  `Keuze`) gebruikt de controle-regel van het vraagstuk. Beide bouwen op `VRAAGSTUKKEN.maak_met`.

## Punten, wachtwoorden, rapporten en het slot
- Punten: regels in `kern/punten.py`; een `Sessie` kent de punten per antwoord toe; elk punt staat in het logboek.
- Wachtwoorden en pincodes alleen via `kern/wachtwoord.py` (pbkdf2, formaat met methode en iteraties).
  Rapporten en export zitten in `kern/rapporten.py` (geeft regels met rollen terug; ook het logboek:
  `antwoorden_lijst`, `punten_regels`, `zet_in_herhaalbak` voor Ouders › Antwoorden, #24); het ouderdeel in
  `terminal/schermen/ouder.py` zet `Scherm.slot` (vergrendelen na inactiviteit).
- **Een datum kiezen** (0.45.0, #105): `kern/datumveld.py` (`DatumVeld`: de cijfers in het patroon `../../....`, de
  cursor, `datum()`, een dag/week/maand verder, `kalender_plekken`, de teksten) en het scherm
  `terminal/schermen/datumkeuze.kies_datum` (het vak, de kalender met de geoefende dagen in de rol `goedvak`, de
  gekozen dag tussen haakjes, een klikzone per dag). Gebruikt in Ouders › Rapporten › Zelf kiezen.
- **Stoppen op slot** (0.23.2, `kern/stopslot.py`): per kind `Instellingen.stoppen_slot`, open te maken met de
  ouderpin (`Opslag.ouder_pin`, 4 cijfers). Zonder ouderpin geldt geen slot (niemand zit vast). `App.start` gaat dan
  meteen naar `vergrendeld_kind` (geen titelscherm, geen "Wie ben jij?"), Esc/Stoppen in het hoofdmenu =
  `App.slotscherm` (Esc of 3× fout = terug), en `zonder_onderbreken` negeert Ctrl-C (ook Ctrl-\ en Ctrl-Z) zolang
  dat kind actief is. Openen: de pin, of `--ouder` › Kinderen › kind › Stoppen op slot.

## Licenties (0.29, werk/licentie.md)
- `kern/licentie.py`: een tijdslicentie per klant (`LA1-…`, JSON + Ed25519-handtekening, `kern/ed25519.py` in zuiver
  Python). `controleer` geeft altijd een `Licentie` (geldig, reden …), nooit een fout. `status(opslag)` gebruikt de
  bewaarde sleutel (`opslag.algemeen("licentie")`) en de laatst geziene datum (de klok terugzetten helpt niet).
- De schakelaar `licentie.ACTIEF` staat uit (alles open); `LEERAVONTUUR_LICENTIE=1` zet hem aan om te testen. Zonder
  geldige licentie = demo; wat de demo toelaat, staat in het leerplan en de schermen, niet in de kern.
- Sleutels maken: `tools/licentie_maken.py`, alleen bij Solve It Now. De geheime sleutel staat buiten de repo
  (`*.key` in `.gitignore`, het script weigert een pad in de repo); het programma kent alleen `PUBLIEKE_SLEUTEL`.
  Er is bewust geen omgevingsvariabele om een andere publieke sleutel te zetten (dan kan iedereen zelf sleutels maken).
- De demo (0.29.1): `Domein.demo` in het leerplan zegt wat open is (`CU.demo_ids()`); `App.demo`, `App.lic` en
  `App.aan_de_beurt()` (herhaalvragen alleen van open onderwerpen); `navigatie.dicht()` zet dichte domeinen grijs (ook in
  Leerstof) en `navigatie.start` weigert ze; Verder valt terug op kiezen; "Wie ben jij?" laat één kind kiezen
  (`kinderen.grijs_kinderen`, ook de grens van een licentie voor n kinderen); het ouderdeel toont alleen Licentie.
  De controle gebeurt in menu's en bij het starten, nooit midden in een oefening; niets wordt gewist.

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
  - **een examen bouwen** = de ouder kiest thema's/onderwerpen en het aantal, een `Reeksplan` met `Hulp.EXAMEN`,
    dezelfde speler, en de `Uitslag` bewaren (dan pas een migratie). "Fris houden" (`herhaling.FRIS_HOUDEN`, na
    `FRIS_DAGEN`) staat ook in het rapport.

## Taal
- Een object met eigen stappen (Zinsdelen, Werkwoordspelling, later Woordsoorten) erft van
  `terminal/stappenhulp.StappenHulp` (tips per stap, spiekbrief, de schakelaars van de `Hulp`).
- **Taal** (0.25, het plan in `docs/taal.md`; de vader: thuis het katholieke leerplan):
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
  het tekstvak (geen eigen scherm). Elke lijst voor het kind wordt nagekeken door een reviewer-agent (werk/autonoom.md).

## Frans (0.66, werk/frans/README.md)
- **Kern:** `kern/frans/`. `accenten.py` = typen en nakijken: snelcodes (e' → é, e` → è, e^ → ê, c, → ç …),
  `normaal` (kleine letters, ’ → ', œ → oe, geen spatie na l'), het lidwoord (`lidwoord`, `kaal`) en `gelijk(a, b,
  accenten)`. In de ASCII-modus (`SP.ZONDER_TEKENS`) tellen de accenten niet mee. Geen toetsenbord heeft œ:
  `snelcode` roept `oe_woord` op, dat een heel woord uit `OE_WOORDEN` (soeur, coeur, oeuf …) meteen met œ schrijft
  (0.77, de vader); poème of Noël blijven zoals ze zijn, in ASCII gebeurt het niet.
- **Woordenschat** (`kern/frans/woordenschat.py`): één onderwerp per thema (`frans.woordenschat.<thema>`) uit één lijst
  (`inhoud/frans/woorden.json`, gemaakt en nagekeken als tabel, zie werk/frans/woordenschat.md). Elk woord staat in een
  Franse en een Nederlandse zin; `fz`/`nz` = het woord zoals het in de zin staat (ook juist: *mange* = eet), `ook` =
  andere juiste Franse vormen, `apart` = nooit samen als keuze, `fout` = een valse vriend. Vormen: `lees_kies`,
  `lees_typ`, `schrijf_kies`, `schrijf_typ` (de leerlijn kiest ze per niveau). Foute keuzes: hetzelfde thema, dezelfde
  soort (zn of niet), geen gedeelde betekenis; te weinig in het thema (werkwoorden) → uit de andere thema's.
  Herhaalbak per woord (`fr/<id>`). Niveaus: Frans begint in het 5de, dus leerjaar "4" heet "begin Frans, 5de
  leerjaar" (`Onderwerp.jaar_naam`; zonder haakjes, want de kop zet het niveau al tussen haakjes).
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
  `bijvoeglijk`, `structuren`) en Wat hoort er niet bij? (`kern/frans/woordveld.py`). De lijsten in `inhoud/frans/`
  worden gemaakt met een script uit de woordenlijst (het geslacht komt altijd uit de lijst) en met de hand geschreven
  lijsten, en dan nagekeken; ids nooit hernoemen.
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
  de passé composé neemt het gat je mee (`je_mee`, zoals F3: *j'ai joué*), anders verklapt *j'* avoir. `_gelijk` neemt ook de spelling van 1990 aan (*diner*, *î → i*, *û → u*).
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
  op 80×24 onder de tekst past; daarom ook `MAX_REGELS = 7`. Een juist antwoord heeft nooit een denkfout. Mijn eigen
  tekst komt uit de instellingen van het kind (`eigen_titel`, `eigen_tekst`; geen migratie) en wordt ingevuld in
  **Ouders › Eigen inhoud** met `scherm.regels_invoer` (meer regels, plakken mag; te veel regels → een melding). De
  herhaalbak bewaart een vingerafdruk van de tekst: verandert de tekst, dan is het een nieuw gat.
- **Gemengd en Door elkaar** (0.76): `Gemengd.vak(vak_id)` mengt alle domeinen van een vak (in de demo alleen de
  demodomeinen); `Gemengd.domein(id, menu)` onthoudt met `menu` het item waarmee je begon, zodat Verder naar
  "Door elkaar › Alle woorden" terugkeert en niet naar een Gemengd dat niet in het menu staat.
- **`_Meetvlak.maat`** (`terminal/invoer.py`) meet met de echte schermgrootte, zodat een model zijn hoogte juist
  berekent.
- **Invoer `frans_tabel`** (`FransTabelInvoer` in `terminal/invultabel.py`): de invultabel met tekstcellen (het model
  is een `Invultabel` met de 6 personen als koppen), ✔/✘ per cel via `o.cel_juist`, de letterbalk onder de tabel.
- **Leerstof bij taalvakken:** `terminal/taalvakken.py` houdt de leerstof ook dicht als `leerstof_tijdens_vraag` uit
  staat (het rijtje van être verklapt het antwoord).

- **Frans in het Frans** (0.99.9, #180, `werk/frans/in-het-frans.md`): het niveau dat het kind kiest, bepaalt de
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
- **Korte teksten in het Frans** (0.99.12, #180): elke vraag in `inhoud/frans/teksten.json` heeft `vraag_fr`,
  `keuzes_fr` (alle keuzes) en `uitleg_fr`. `KorteTeksten.vraag` zet de talen: Normaal = de Franse vraag (de keuzes
  Nederlands), Moeilijk = ook `T.opties_in(v, keuzes_fr)`; "Waar staat het?" krijgt `WAAR_VRAAG_FR`. `diagnose` zet een
  Franse keuze terug naar de Nederlandse, `uitleg` is een `Tweetalig`. De leestips (`LEES_TIPS_FR`) en de tweede tip
  (alinea, lijstje, tabel, tussentitel: `hulp_fr`) staan in `VERTALING`. Raad het woord houdt Nederlandse keuzes (de
  betekenis is de oefening). `TestKorteTeksten` bewaakt de velden; `LATER` in de tests is nu leeg.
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
  Stappen krijgt het maatje de hele kolom (`vraagstuk_indeling(klad=False, stappen=...)`). Een lange tip groeit in de
  spiekbrief (`groei_tip`); na het nakijken is de uitleg zo hoog als nodig (tot `UITLEG_H`).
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
- `terminal/vak.py`: een vak met een rand en een titel in de rand (zoals btop), een toets in de onderrand (klikbaar),
  een rand in de rol `rand_focus` voor het vak waar het kind typt, en scrollen (`lijst`, `scroll_rand`, `scroll_stap`:
  PgUp, PgDn, het wiel, een klik in de rand). In ASCII-modus worden de randen + - | (`tekens.py`).
- `terminal/indeling.py`: welk vak waar staat. Van 80×24 groeien de vakken mee tot 120×40; daarboven (bv. de tty,
  240×67) blijft het blok zo groot en staat het in het midden. Bovenaan de reeks (een vak vanaf 30 rijen), links Vraag,
  Tip en Spiekbrief (`verdeel`), het klad als kolom (alleen waar er een klad is), rechts het maatje; met het
  klokvenster open blijft de kolom van het maatje leeg. Geen enkel scherm telt zelf kolommen. Ook de vaste maten
  (`HOOG`, `KLAD_ONDER`, `UITLEG_MIN`) en hoeveel regels een melding, hint of kop hoogstens krijgt (`KOP_MAX`,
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
- Tests: `tests/test_vakken.py` (de indeling; elk invoer-object en elk model past op 80×24, 100×30, 120×40 en 240×67).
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
- Hoogstens **10 items per menu** (cijfertoetsen 1–9 en 0; test). Het hoofdmenu (0.23, de vader) staat in groepen
  met kopjes (`Scherm.menu(koppen=, grijs=)`): ▶ Verder, Herhalen · VAKKEN (Wiskunde, Taal, Frans (0.66); grijs wat
  `CU.BINNENKORT` is; Leerstof = de spiekbrieven, met eerst "Welk vak?" als meer vakken spiekbrieven hebben) · JIJ
  (Mijn avatar, Winkel) · FEEDBACK (Zeg het ons) · Stoppen (toets 0): 10 keuzes, het menu is vol. Vóór er meer
  bijkomt (Examens, Avontuur) eerst met de vader een oplossing kiezen.
  Verder: een reeks die tot het resultaat komt, is "af" (`App.oefening_af`); dan stelt Verder eerst herhalen voor.
  Herhalen is een menu (0.24): Mijn herhaalvragen (`App.herhaalvragen`) en Gemengd oefenen (`schermen/gemengd.py`).
- Spiekbrieven met dezelfde titel binnen een domein worden één keer getoond, dus dezelfde titel = dezelfde
  spiekbrief (test).
- Instellingen: het kind kiest in Mijn avatar › **Schermkleuren** (L); de rest staat per kind bij de ouder
  (Ouders › Kinderen › kind › **Weergave**). Er is geen menu Opties meer.
- Over de indeling van de menu's beslist de vader: eerst een voorstel, dan bouwen.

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
  Stappen krijgt het maatje de hele kolom (`vraagstuk_indeling(klad=False, stappen=...)`). Een lange tip groeit in de
  spiekbrief (`groei_tip`); na het nakijken is de uitleg zo hoog als nodig (tot `UITLEG_H`).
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
- `terminal/vak.py`: een vak met een rand en een titel in de rand (zoals btop), een toets in de onderrand (klikbaar),
  een rand in de rol `rand_focus` voor het vak waar het kind typt, en scrollen (`lijst`, `scroll_rand`, `scroll_stap`:
  PgUp, PgDn, het wiel, een klik in de rand). In ASCII-modus worden de randen + - | (`tekens.py`).
- `terminal/indeling.py`: welk vak waar staat. Van 80×24 groeien de vakken mee tot 120×40; daarboven (bv. de tty,
  240×67) blijft het blok zo groot en staat het in het midden. Bovenaan de reeks (een vak vanaf 30 rijen), links Vraag,
  Tip en Spiekbrief (`verdeel`), het klad als kolom (alleen waar er een klad is), rechts het maatje; met het
  klokvenster open blijft de kolom van het maatje leeg. Geen enkel scherm telt zelf kolommen. Ook de vaste maten
  (`HOOG`, `KLAD_ONDER`, `UITLEG_MIN`) en hoeveel regels een melding, hint of kop hoogstens krijgt (`KOP_MAX`,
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
- Tests: `tests/test_vakken.py` (de indeling; elk invoer-object en elk model past op 80×24, 100×30, 120×40 en 240×67).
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
- Hoogstens **10 items per menu** (cijfertoetsen 1–9 en 0; test). Het hoofdmenu (0.23, de vader) staat in groepen
  met kopjes (`Scherm.menu(koppen=, grijs=)`): ▶ Verder, Herhalen · VAKKEN (Wiskunde, Taal, Frans (0.66); grijs wat
  `CU.BINNENKORT` is; Leerstof = de spiekbrieven, met eerst "Welk vak?" als meer vakken spiekbrieven hebben) · JIJ
  (Mijn avatar, Winkel) · FEEDBACK (Zeg het ons) · Stoppen (toets 0): 10 keuzes, het menu is vol. Vóór er meer
  bijkomt (Examens, Avontuur) eerst met de vader een oplossing kiezen.
  Verder: een reeks die tot het resultaat komt, is "af" (`App.oefening_af`); dan stelt Verder eerst herhalen voor.
  Herhalen is een menu (0.24): Mijn herhaalvragen (`App.herhaalvragen`) en Gemengd oefenen (`schermen/gemengd.py`).
- Spiekbrieven met dezelfde titel binnen een domein worden één keer getoond, dus dezelfde titel = dezelfde
  spiekbrief (test).
- Instellingen: het kind kiest in Mijn avatar › **Schermkleuren** (L); de rest staat per kind bij de ouder
  (Ouders › Kinderen › kind › **Weergave**). Er is geen menu Opties meer.
- Over de indeling van de menu's beslist de vader: eerst een voorstel, dan bouwen.
