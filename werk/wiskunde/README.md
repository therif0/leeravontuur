# Wiskunde: de kaart (alle hiaten L3–L6 tegen de schooldemo)

**Status:** afgewerkt: L3–L6 gebouwd in W1–W9 (0.46.0–0.54.0, 9/12/2026), daarna Getallenkennis (0.99.12). Hier blijven de kaart en
de ideeën die nog open zijn (vooral L1–L2). De demo schoof op naar rond half augustus 2027 (`docs/koers.md`).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** klaar en samengevoegd. Enkel de geparkeerde stukken blijven open (#95, #128 en de bestanden in deze map).
- **Werkwijze (CLAUDE.md, "meerdere versies tegelijk"):** de versies na elkaar bouwen zonder stop per fase; elke
  versie op een eigen branch, **gestapeld** op de vorige (`w1-bouwstenen` → `w2-getallen` → …), met een PR naar
  `main`, hetzelfde bewijs en een kort bericht. Kleine keuzes zelf nemen en onder "Keuzes" in de PR zetten (en hier
  onder **Afwijkingen**). **Toch stoppen en vragen bij:** een databankmigratie, een wijziging aan het hoofdmenu, iets
  dat ingaat tegen een keuze van de ontwikkelaar, of een test die niet netjes op te lossen is. De ontwikkelaar voegt zelf samen;
  Claude maakt geen tags of releases (403) en verwijdert geen branches.
- **Na elke versie:** dit bestand bijwerken (vinkje, ▶ naar de volgende, afwijkingen) in dezelfde branch, en de
  ontwikkelaar een kort bericht: wat er nieuw is, de testoutput (laatste regels), de PR-link.
- **Fouten onderweg (de ontwikkelaar, 9/12):** blokkeert ze (crash, verkeerd nakijken, onbruikbaar scherm): meteen
  oplossen in de lopende branch; anders meteen een GitHub-issue, kort en makkelijk op te lossen beschreven.
- **Wacht op de ontwikkelaar:** niets.
- **Bewijs per versie:** `python3 -m unittest discover -s tests` (alles groen); de lange aapjestest
  `LEERAVONTUUR_AAP=3000 LEERAVONTUUR_AAP_SEEDS=20 LEERAVONTUUR_AAP_RONDES=3 python3 -m unittest discover -s tests -p test_stabiliteit.py`;
  `-p test_gemengd.py -k aapjes`; elk nieuw scherm echt bekeken in tmux 120×30 (`TERM=xterm-256color`, op een kopie
  van de gegevens via `LEERAVONTUUR_DATA`); de afkap-meting (geen afgekapte tekst bij de nieuwe onderwerpen).
- **Per nieuw onderwerp altijd:** `Onderwerp`-subklasse in `kern/wiskunde/…` + leerlijn-JSON in
  `inhoud/leerlijnen/` + (nieuwe module) import in `kern/catalogus.py` + een regel in
  `terminal/curriculum/wiskunde.py` + het id in `BEWAARD` (`tests/test_menu_architecture.py`) + het id in
  `NOG_TE_BESCHRIJVEN` (`tests/test_handleiding.py`) + een stuk Leerstof (spiekbrief) + tests + CHANGELOG, VERSIE
  (`leeravontuur/__init__.py`), README-lijst, `python3 docs/tools/handleiding.py`.
- **Valkuilen:** hoogstens 10 per menu; bewaarde ids nooit hernoemen (een onderwerp dat van domein verhuist,
  houdt zijn kern-id; zie Afwijkingen voor de menu-ids); `keuze` (`terminal/schatten.py`) hangt aan een
  vraagstukverhaal (`Keuze` in `kern/modellen.py`), B1 maakt een algemene; `terminal/rooster.py` is het
  cijferrooster, het rasterveld bouwt op `VeldInvoer` (`terminal/balk.py`); teksten voor het kind in de kern
  (`kern/werkwijze.py`), nooit in een scherm; een getypt teken via `scherm.teken_van(k)`; alles past in 120×30;
  `test_oefenscherm` alleen via discover (`from hulp import`); na een sed-bewerking van gelijke lengte
  `__pycache__` wissen.
- **Hulpmiddelen** (in de scratchpad, niet in de repo; kunnen verdwijnen): `beelden.py`/`vergelijk_alle.py`
  (beelden vergelijken), `afkap.py`/`afkap2.py` (afgekapte tekst meten), `st4/` (de kaart van de code bijwerken:
  `merge.py all`, `build_extra.py`, `check.py`). Zijn ze weg: de suite en tmux volstaan als bewijs; de kaart van de
  code (`leeravontuur structuur/`) wordt dan pas na de demo bijgewerkt (melden).

## Gekozen (de ontwikkelaar, 8/12/2026)
- Het plan en de planning hieronder; **alle clusters C1–C9 zoals aanbevolen** (de tabellen per cluster, met de
  regels "anders:").
- **De menu-indeling:** 10 wiskundedomeinen, Breuken en procenten wordt **Breuken** + **Procenten**, nieuw
  **Data, kans en logica**. Het hoofdmenu verandert niet.
- 1–10 februari bevroren; de snijlijn hieronder als het krap wordt.
- **Inpassen, niet verspreiden** (de ontwikkelaar en zijn team, 8/12): wat bij een bestaand onderwerp past, wordt daar een
  extra soort vraag (door elkaar in dezelfde reeks), geen nieuw menu-item; anders wordt het te verspreid. Een nieuw
  onderwerp alleen als niets past. Zo gaan de "NIEUW"-onderwerpen van de kaart (vragen alleen als het niet duidelijk
  is):

  | Was nieuw | Wordt een soort vraag bij |
  |---|---|
  | Vergelijken en ordenen | Getallen › Getallenlijn (gedaan in W1) |
  | Getallen lezen en schrijven | Getallen › Plaatswaarde |
  | Patronen (getallenrijen) | Getallen › Getallenlijn |
  | Handig rekenen | Hoofdrekenen › Slim × en : en Optellen en aftrekken |
  | Bewerkingen begrijpen | verdeeld over de onderwerpen van Hoofdrekenen |
  | Foutenjager | Cijferen (een soort vraag bij elke bewerking) |
  | Kalender | Tijd, geld en snelheid › Tijd |
  | Aflezen (thermometer, weegschaal, maatbeker) | Meten (en de thermometer van de Getallenlijn) |
  | Meten in het echt | Meten › Maten gemengd |
  | Gemiddelde | Vraagstukken |

  Blijven nieuw (niets past): Verhoudingen, Figuren, Spiegelen en het domein Data, kans en logica.

## Fasen
- [x] **W1 · 0.46.0 · `w1-bouwstenen`:** B1 Keuze (een gewone meerkeuzevraag a/b/c/d voor elk onderwerp, muis en
  toetsen), B3 vergelijken met ≤ en ≥, B2 Ordenlijst (getallen in volgorde zetten: pijltjes of muis), het domein
  Breuken en procenten gesplitst in Breuken en Procenten. Geen nieuwe onderwerpen behalve wat de bouwstenen toont.
  **Af:** suite, aapjestests, tmux 80×24 (toetsen en muis); PR geopend.
- [x] **W2 · 0.47.0 · `w2-getallen`:** C1 (Vergelijken en ordenen verder: breuk/%/komma door elkaar; Getallen
  lezen en schrijven met B7 bij Plaatswaarde, Patronen bij de Getallenlijn, Plaatswaarde+, Getallenlijn+, Afronden+;
  zie "Inpassen") + de leerlijnen van C2 (L3 tot 1 000, alle tafels in L3,
  TE × TE, rest, kommagetallen tot 1 d, × 0,5 in L5).
  **Af:** suite, aapjestests, tmux 80×24; PR geopend. Zie Afwijkingen (breuk/%/komma → W4, rest en × 0,5 → W3).
- [x] **W3 · 0.48.0 · `w3-rekenen`:** C2 Handig rekenen, Bewerkingen begrijpen; C3 (schatten, Foutenjager, rest met
  een kenmerk).
  **Af:** suite, aapjestests, tmux 80×24; PR geopend. Zie Afwijkingen.
- [x] **W4 · 0.49.0 · `w4-breuken`:** B4 Invultabel, B8 het geheel zoeken; C4; C9 Verhoudingen.
  **Af:** suite, aapjestests, tmux 80×24; PR geopend. Zie Afwijkingen.
- [x] **W5 · 0.50.0 · `w5-meten`:** C5 (met B6 verticale schaal: Aflezen) + C6.
  **Deelplan:** (1) C6 kern: Klok tot op 1 minuut in L3, dagdelen, ankerstap (soort + tip); Tijd + `kalender`
  (dagen tellen, welke dag) en `eeuw` (jaartal → eeuw); Geld + `stukken` (zo weinig mogelijk munten en biljetten,
  met de invultabel B4) en `winst` (winst en verlies); Snelheid vanaf L5 met ronde tijden. (2) C5 leerlijnen:
  oppervlakte (m², dm², cm²) vanaf L4 in de eenhedentabel; Formules + ruit, regelmatige veelhoek, oppervlakte van
  balk en kubus, cilinder, de formule in woorden (meerkeuze); Schaal vanaf L5 (de schaal zoeken in L6). (3) B6 de
  verticale schaal (thermometer, maatbeker, weegschaal) + een verborgen kern-onderwerp `wiskunde.meten.echt`
  ("Meten in het echt": aflezen, referentiematen, de eenheid kiezen, bruto/netto/tarra) dat tussen de vragen van
  Meten › Maten gemengd komt (geen nieuw menu-item).
  **Af:** suite, aapjestests, tmux 80×24; PR geopend. Zie Afwijkingen.
- [x] **W6 · 0.51.0 · `w6-meetkunde-data`:** B5 Rasterveld + B6 weergaven; C7 + C8 (het domein Data, kans en
  logica); C9 de nieuwe vraagstukstructuren.
  **Deelplan:** (1) B5 het rasterveld (een invoer-object: vakjes kleuren met pijltjes + spatie of een klik, zoals het
  honderdveld) + nieuw **Meetkunde › Spiegelen** (spiegelen over een as op het rasterveld; symmetrieassen tellen en
  draaien herkennen als keuzevraag). (2) B6 figuren en lijnen op het rooster + nieuw **Meetkunde › Figuren** (vlakke
  figuren benoemen en eigenschappen, wie ben ik, ∥ en ⊥, ruimtefiguren: ribben, zijvlakken, hoekpunten, een grondplan
  met getallen, de ontvouwing van een kubus) + Schatkaart: het assenstelsel vanaf L5. (3) Het domein **Data, kans en
  logica** (10de domein, vóór Vraagstukken) met **Tabellen en grafieken** (staafdiagram, lijndiagram en tabel
  aflezen; de mediaan), **Kans** (zeker, mogelijk, onmogelijk; de kans als breuk) en **Sorteren en logica** (Venn als
  beeld, keuzevraag). (4) C9: de nieuwe structuren bij Vraagstukken › Oplossen (gemiddelde, ongelijke verdeling,
  mengsel, intrest, groeipercentage).
  **Af:** suite, aapjestests, tmux 80×24; PR geopend. Zie Afwijkingen.
- [x] **W7 · 0.52.0 · `w7-aanvullingen`** (de ontwikkelaar, 9/12: "actie"): wat in W6 vergeten werd (C7, C9).
  **Deelplan:** (1) Hoeken vanaf L3: `vergelijk` (met een rechte hoek, <, = of >), `ordenen` (L4+, de ordenlijst),
  `samenstellen` (L3 zonder graden, L4+ in graden). (2) Schatkaart: `route` (L4+) en `assen_route` (L5+): start bij S,
  ga zoveel naar rechts en omhoog. (3) Figuren: `aanzicht` (L5+): het grondplan als invultabel (B4, nu met meer
  rijen), vul de hoogte van voren in. (4) Vraagstukken: de structuur `dichtheid` (L6, m1). (5) De bronbestanden die
  af zijn naar `werk/afgewerkt/` (de ontwikkelaar vroeg het, 9/12); wat nog een open stuk heeft, blijft hier.
  **Af:** suite, aapjestests, tmux 80×24 en 120×40 (toetsen en muis, ook Hoeken in L3); PR geopend. Zie Afwijkingen.
- [x] **W8 · 0.53.0 · `w8-getallenrelaties`** (de ontwikkelaar, 10/12: de weken over gaan naar "de rest van Wiskunde"
  en Taal; plan goedgekeurd). **Deelplan:** (1) **Getallenrelaties** (het werkblad "Structuur van 2500, 5000, 7500 en
  10 000", Kompas 4): bij Plaatswaarde de soorten `relatie` ("7500 is _ keer 2500", het dubbel, de helft, een breuk
  van, n H meer of minder, samen) en `spin` (één getal, omschrijvingen met een leeg vakje, in de invultabel); L3 tot
  1 000, L4 tot 10 000, L5 tot 1 000 000, L6/m1 ook kommagetallen; denkfout meer/minder omgedraaid (de fout op het
  blad), E/T/H/D verward, keer/plus verward. (2) Een getal in woorden **typen** op Moeilijk (B7). (3) De
  **Foutenjager bij × en :** en de **negenproef** als tip. (4) **Grootteorde** (nagekeken lijst) en een **aantal
  schatten** met een stippenveld dat verdwijnt. (5) De heuristiek als tip bij Vraagstukken ("Een tekening helpt
  hier"). (6) Het aanzicht **van rechts** (Figuren).
  **Af:** suite, aapjestests, tmux 80×24 en 120×40; PR geopend. Zie Afwijkingen.
- [x] **W9 · 0.54.0 · `w9-rasterveld-extra`** (#128; de ontwikkelaar koos 10/12 om het toch vóór de demo te doen): breuk ×
  breuk op het rasterveld, zelf een staafdiagram maken, figuurpatronen, verschuiven bij Spiegelen, de kans-simulatie
  als beeld zonder punten. Wat niet netjes in 120×30 past, valt af (melden).
  **Af:** alle vijf gebouwd (niets viel af); suite, aapjestests, tmux 80×24 en 120×40; PR geopend. Zie Afwijkingen.
- [x] **Taal (naast W8–W9; klaar in 0.65.0):** eerst de kaart `werk/taal/README.md` (een documenten-PR); na de antwoorden van de ontwikkelaar
  T1 · 0.55.0, T2 · 0.56.0 … tot 31/1; wat niet af is, gaat na de demo.
- [ ] **Bevroren · 0.5x.y (1–10 feb):** alleen fouten; volledige test (elk onderwerp × niveau, tmux); generale
  repetitie op de laptop van de ontwikkelaar. Geen demo-gegevens: de demo begint leeg (de ontwikkelaar, 10/12).

## Afwijkingen en kleine keuzes (bijhouden per versie)
- **W1:** "Vergelijken en ordenen" (C1) kwam al in W1, om de bouwstenen te tonen, en werd na de regel "inpassen" van
  de ontwikkelaar soorten vragen bij de **Getallenlijn** (`vergelijk`, `klopt` = ≤ ≥ vanaf L4, `grootste` = meerkeuze,
  `orden` = ordenlijst; 5 getallen en ook van groot naar klein vanaf L5). Geen nieuw kern-id, geen nieuw menu-item.
- **W1:** de menu-ids van Breuken en Procenten zijn nieuw (`wiskunde.breuken.*`, `wiskunde.procenten.*`); ze worden
  nergens bewaard ("Verder" bewaart het kern-id). De domein-ids staan wel in de Gemengd-keuze: een bewaarde
  `wiskunde.breuken_procenten` leest als Breuken + Procenten (`kern/instellingen.py`, GESPLITSTE_THEMAS; geen
  migratie, de opslag verandert niet).
- **W1:** ≤ en ≥ typt het kind als `<=` en `>=` (een toetsenbord heeft ze niet); bij "Welk teken past?" telt elk teken
  dat klopt (3 ≤ 5 is ook juist). Meerkeuze: geen tweede kans (zoals Schatten: raden is te makkelijk); de ordenlijst
  wel. In ASCII-terminals worden ≤ ≥ tot < > (één teken blijft één teken).
- **W2:** alles ingepast, geen nieuw onderwerp en geen nieuw menu-item. **Plaatswaarde** kreeg de soorten `lezen`
  (meerkeuze: hoe lees je het getal?), `schrijven` (woorden → cijfers), `herstructureren`, `miljoen` (vanaf L5) en
  `romeins` (L6, m1). **Getallenlijn** kreeg `rij` (tellen met sprongen), `voor_na`, `patroon` (vanaf L4: × 2 of × 3,
  een groeiende sprong, om beurten + en −) en `afstand` (vanaf L5, waar negatieve getallen beginnen; de lijn heeft
  hoogstens 31 streepjes). Getallen in woorden schrijft het programma volgens de Taalunie (`kern/getalwoorden.py`).
- **W2, uitgesteld:** breuk, procent en kommagetal door elkaar vergelijken → W4 (bij C4); een aantal schatten en de
  grootteorde → W3 (C3) of later (de grootteorde vraagt een lijst met wereldkennis die de ontwikkelaar nakijkt); deling met
  rest → W3 ("rest met een kenmerk"); × 0,5 → W3 (Handig rekenen); een getal in woorden **typen** (B7) blijft een
  keuzevraag (staat op de snijlijn); figuurpatronen → W6 (B5 Rasterveld).
- **W2, leerlijnen volgens de bronbestanden:** plusmin rekent met kommagetallen tot 2 cijfers na de komma in L4 en
  3 in L5–L6 (volgens de bronbestanden; vroeger minder); L3: tot
  1 000 en alle tafels met delen; Splitsen: TE × TE vanaf L4. **Fout hersteld:** × en : met 0,1, 0,01 en 0,001
  kwamen nooit (een float in de leerlijn); dat raakt ook m1.
- **W2, kleine fout hersteld:** een lang getal brak over twee regels op een duizendtalspatie (`terminal/tekst.py`
  houdt het nu heel; getest).
- **W3:** alles ingepast, geen nieuw onderwerp of menu-item. **Maal- en deeltafels** kreeg `rest`, `namen` (product,
  quotiënt), `volgorde` (rekenvolgorde, met haakjes vanaf L5) en `verhaal`; **Optellen en aftrekken** `schakelen`,
  `gelijk_verschil`, `namen` (som, verschil), `verhaal` en `welke_manier`; **Slim × en :** `maal_handig` (× 5, × 50,
  × 25, × 0,5, × 0,25), `schakelen` en `welke_manier`. De code staat samen in `kern/wiskunde/inzicht.py`.
  **Deelbaarheid** kreeg `rest` (de rest met het kenmerk, vanaf L4); **Schatten en controleren** vragen zonder
  verhaal (`bewerking`, en `genoeg` vanaf L4: 30 % van de vragen); **Cijferen** de **Foutenjager** bij optellen en
  aftrekken (20 % van de vragen; kies de kolom waar het misging, de som staat boven de opties).
- **W3, anders dan de aanbeveling:** delen met rest typt het kind als `7 r 1` (of `7 rest 1`) in het gewone
  antwoordvak, niet in het restvak van de staartdeling (dat hoort bij het rooster). De Foutenjager zit bij + en −,
  nog niet bij × en : (komt in de bevroren periode alleen als er tijd is). De negenproef staat er nog niet bij als
  tip (de uitleg toont gewoon de juiste kolom).
- **W3, nakijken door de ontwikkelaar:** de 16 korte verhalen bij "Welke bewerking past?"
  (`inhoud/vraagstukken/bewerkingsverhalen.json`) en de dingen bij "genoeg geld?" (`DINGEN` in
  `kern/wiskunde/vraagstukken.py`).
- **W3, kleine keuzes:** bij de nieuwe soorten van Slim × en : mag het klad, maar het moet niet (het klad blijft
  verplicht bij splitsen en compenseren). Schatten zonder verhaal wordt pas gekozen nadat de vraag met verhaal
  gemaakt is: zo blijven de vragen met hetzelfde zaad dezelfde (de vastgelegde tests van 0.39). Een quotiënt dat
  zelf in de splitsing staat (125 : 5 = 100 : 5 + 25 : 5) komt niet meer: de tip verklapte het antwoord.
- **W3, schermen:** na het nakijken van een meerkeuzevraag staan alleen nog de juiste en de gekozen optie (zo past
  de uitleg op 80×24); een lange vraag boven een invoer-object loopt over hoogstens 3 rijen, en in een zin worden
  + − × : niet meer uit elkaar gezet.
- **W3, gezien (niet opgelost, melden):** de tip van Cijferen zegt nog "Druk ? terwijl je in een vakje staat" (de
  hulptoets is F1).
- **W4:** ingepast waar het kon. **Herkennen** kreeg `geheel` (L3+, met klad), `getallenas` (L4+), `onecht` (L5+)
  en `deling` (L6); **Optellen en aftrekken** ongelijknamig vanaf L4 en de denkfouten "plus en min verwisseld" en
  "omgedraaid"; **Breuk van een getal** `maal_breuk` (L5), `deel_breuk` en `nat_deel` (getal : breuk, L6);
  **Procent van een getal** `geheel` (L5+); **Korting en btw** stijging en daling vanaf L6; **Omzetten** de soort
  `paraat`, ook als snelrekenen (`snelrekenen.paraat`, een nieuw bewaard id); **Getallenlijn** breuk, kommagetal en
  procent door elkaar bij vergelijken en ordenen (vanaf L5, 30–40 % van die vragen). Eén nieuw onderwerp:
  **Vraagstukken › Verhoudingen** (`wiskunde.vraagstukken.verhoudingen`, 4de item), met `tabel` (L4+, de invultabel),
  `regel_van_drie` en `soort_evenredig` (L5+), `gelijke_verhouding` en `relatief` (L6).
- **W4, gestapeld:** breuken staan zoals op papier in Breuken en Procenten (`Onderwerp.gestapeld`,
  `terminal/breuk.py`). De uitleg wordt alleen gestapeld als ze zo in het vak past, anders blijft ze op één regel
  (issue #124). Het antwoord: twee vakjes (teller, noemer), `/` of `↓` gaat naar de noemer, een gemengd getal krijgt
  een vakje voor het gehele getal.
- **W4, uitgesteld:** breuk × breuk op het rasterveld → W6 (B5, nu met de breukbalk en de uitleg); procent als
  factor (× 1,21) → W6, samen met de structuur groeipercentage (C9). De bronbestanden blijven in deze map (zoals
  W1–W3).
- **W4, kleine keuzes:** de invultabel heeft een tweede kans (zoals de ordenlijst; meerkeuze niet); Enter kijkt pas
  na als alle vakjes ingevuld zijn; geen negatieve getallen in een verhoudingstabel. De opties van "recht of omgekeerd
  evenredig?" staan altijd in dezelfde volgorde. Een bedrag (€ 6) breekt niet meer over twee regels. Plaatswaarde:
  "schrijf als getal" met heel veel stukken (m1) maakt een ander getal, zodat de vraag op 2 regels past.
- **W4, fouten onderweg (issues, de nieuwe regel):** #122 "Druk ?" in de tip van Cijferen, #123 een uitdrukking breekt
  midden in "1 × 9", #124 de uitleg van breuken blijft plat als ze gestapeld niet past.
- **W4, nakijken door de ontwikkelaar:** de situaties bij "recht of omgekeerd evenredig?" en de verhalen bij de regel van drie
  en verhoudingsgewijs vergelijken (`kern/wiskunde/verhoudingen.py`: `SITUATIES`, `DRIE`, `RELATIEF`).

- **W5:** alles ingepast. **Meten in het echt** (`wiskunde.meten.echt`) is een kern-onderwerp zonder eigen menu-item:
  in **Maten gemengd** (Reeks van 10 en Vrij oefenen, niet de Tabel-oefening) is 1 vraag op 4 een vraag in het echt
  (`MatenMetEcht` in `kern/wiskunde/echt.py`). De antwoorden staan onder het eigen id (een nieuw bewaard id, geen
  migratie; `reeks.vaardigheid_van`), zodat herhalen en Gemengd ze gewoon kennen; het menu-item Maten gemengd telt
  beide ids. De verticale schaal (B6, `Meetschaal`) heeft hoogstens 9 streepjes (past bij 80 × 24) en de waarde ligt
  altijd op een streepje; de weegschaal wijst aan met ◀, de thermometer en de maatbeker zijn gevuld.
- **W5, leerlijnen:** Meten in het echt: L3 aflezen (thermometer, maatbeker), schatten, de eenheid kiezen; L4 +
  weegschaal en bruto/netto/tarra; vanaf L5 onder nul en kommagetallen. Formules: L5 + ruit, regelmatige veelhoek,
  de formule in woorden; L6/m1 + oppervlakte van balk en kubus, cilinder. Schaal L5 zonder "de schaal zoeken" (L6).
  Oppervlakte in de eenhedentabel in L4 alleen m², dm², cm² (`opp_eenheden`). Klok L3 per minuut; Tijd: weekdag
  vanaf L3, kalender vanaf L4, eeuw vanaf L5; Geld: stukken vanaf L3 (zonder 50 c in L3), winst vanaf L5; Snelheid
  vanaf L5 met ronde tijden.
- **W5, kleine fouten hersteld:** "Wat is de volume?" werd "Wat is het volume?"; een maat (50 g) breekt niet meer
  over twee regels (`terminal/tekst.py`, getest).
- **W5, nakijken door de ontwikkelaar:** de referentiematen (een appel ± 200 g …) en de situaties bij "welke eenheid?"
  (`kern/wiskunde/echt.py`, REFERENTIES en EENHEID_KIEZEN).
- **W6:** drie nieuwe onderwerpen en één nieuw domein, zoals afgesproken: **Meetkunde › Spiegelen**
  (`wiskunde.meetkunde.spiegelen`) en **Meetkunde › Figuren** (`wiskunde.meetkunde.figuren`), en het 10de domein
  **Data, kans en logica** vóór Vraagstukken met `wiskunde.data.grafieken`, `wiskunde.data.kans` en
  `wiskunde.data.logica`. Vraagstukken is nu het 10de domein: in het menu kies je het met **0** (zoals een 10de
  onderwerp). Het gemiddelde zelf bestond al: nieuw is de ontbrekende dag (`gemiddelde/terug`). De mediaan staat bij
  Tabellen en grafieken (L6; even aantallen vanaf m1).
- **W6, bouwstenen:** B5 het rasterveld (`Rasterveld`, `terminal/rasterveld.py`: vakjes kleuren met de pijltjes en de
  spatie of een klik); B6 als tekeningen in lijntekens boven de keuzes (figuren, lijnen, het Venndiagram), een
  grondplan (`Grondplan`), een staaf- en lijndiagram (`Diagram.regels()`: één tekst, de terminal kleurt alleen) en
  een tabel om af te lezen (`Tabel`).
- **W6, niet gebouwd (geparkeerd in issue #128):** breuk × breuk op het rasterveld (uitgesteld uit W4), zelf een
  staafdiagram maken op het rasterveld, figuurpatronen, verschuiven bij Spiegelen en de kans-simulatie als beeld.
  Het lijndiagram toont punten zonder lijnen ertussen (lijnen in tekens zijn onleesbaar).
- **W6, kleine keuzes:** het assenstelsel komt in L5 (−3 tot 3) en L6 (−4 tot 4), met negatieve getallen (die kennen
  ze van de thermometer). Bij "welke figuur is dit?" staat een naam die ook juist is (een vierkant is ook een
  rechthoek) nooit tussen de foute keuzes. Of een ontvouwing een kubus geeft, rekent het programma uit door een
  dobbelsteen over de vakjes te rollen (alle 35 vormen van 6 vakjes: precies 11 zijn juist, getest). Een staaf- of
  lijndiagram bij een keuzevraag is lager, zodat het met de keuzes in 80 × 24 past. De plant in het lijndiagram
  groeit altijd; temperaturen worden nooit opgeteld. Bij "welk getal hoort er niet bij?" is er nooit een tweede
  kenmerk dat een ander getal apart zet (getest). Een prijs stijgt hoogstens 25 %; intrest is 1 tot 5 %. Een procent
  als factor (`× 1,2`, `× 0,8`) telt in het klad als een getal uit het verhaal.
- **W6, nakijken door de ontwikkelaar:** de eigenschappen bij "wie ben ik?" (`kern/wiskunde/figuren.py`, `EIGENSCHAPPEN`), de
  diagrammen en hun vragen (`kern/wiskunde/data.py`, `STAVEN`, `LIJNEN`), de kenmerken van het Venndiagram
  (`KENMERKEN`) en de mengsels (`inhoud/vraagstukken/werelden.json`, `meng`).

- **W7 (ingehaald, vergeten in W6):** Hoeken vergelijken, ordenen en samenstellen, de route op de Schatkaart, het
  aanzicht bij Figuren en de structuur dichtheid stonden afgesproken in C7 en C9, maar waren niet gebouwd en ook niet
  bij de Afwijkingen gezet. Alles ingepast in bestaande onderwerpen: geen nieuw kern-id, geen menu-item, geen migratie.
- **W7, kleine keuzes:** de start van een route staat als **S** op de kaart (een ● is al het teken voor het juiste
  vakje). Een aanzicht alleen **van voren** (van rechts is dezelfde oefening gedraaid; niet gebouwd). Samenstellen in
  L3 zonder graden: alleen combinaties met scherp, recht en stomp (2 rechte = gestrekt, 4 rechte = vol, recht + scherp
  = stomp …). Bij ordenen liggen de hoeken minstens 10° uit elkaar. De invultabel (B4) kan nu meer rijen (het
  grondplan staat erin, de laatste rij is in te vullen). Dichtheid: massa (V × d), volume (m : d) en een balk
  (l × b × h, dan × d).
- **W7, bronbestanden:** de 30 bestanden die helemaal gebouwd zijn, staan nu in `werk/afgewerkt/` (de ontwikkelaar, 9/12).
  Hier blijven de bestanden met een open stuk: tabellen-grafieken, kans, spiegelen-symmetrie, patronen en
  bewerkingen-breuken (#128, af in W9); getallen-lezen-schrijven, cijferen, afronden-schatten en vraagstukken (af in W8);
  tafels (de tafelkaart in het rapport, na de demo);
  getallen-tot-100 en optellen-aftrekken-tot-100 (L1–L2, na de demo); breuken.md (af: breuken leren zien kwam in 1.20.0) en
  rekentaal.md (af: wat nog ontbrak, kwam in 1.21.0). De L1–L2-stukken van de afgewerkte bestanden komen na de demo.
- **W7, nakijken door de ontwikkelaar:** de stoffen en hun massa per cm³ (`kern/wiskunde/vraagstukken.py`, `STOFFEN`) en de
  hoeken samenstellen zonder graden (`kern/wiskunde/meetkunde.py`, `SAMEN_ZONDER_GRADEN`).
- **W8, kleine keuzes:** de getallenrelaties zijn twee soorten bij Plaatswaarde (geen nieuw kern-id, geen menu-item):
  `relatie` (één zin met …) en `spin` (4 omschrijvingen van één getal in de invultabel; geen klad). Een verschil van
  1 H of 1 D is te makkelijk: een "n H meer/minder" heeft altijd n ≥ 2. Een getal in woorden typen alleen op Moeilijk
  en Heel moeilijk (L6, m1); spaties, koppeltekens, hoofdletters en "één"/"een" tellen niet. De Foutenjager bij × en
  : (vanaf L4, 15 % van de vragen) toont de uitwerking regel per regel; je kiest de regel met de fout (hoogstens 4
  regels, a–d), de regels erna rekenen netjes verder met die fout; de negenproef staat in de tip en in de uitleg. Bij
  de staartdeling zit de fout altijd in de laatste stap (anders worden de cijfers van het quotiënt onmogelijk).
  Grootteorde en aantal schatten zijn soorten zonder verhaal bij Schatten (zoals de kale bewerking): de grootteorde
  komt uit `inhoud/vraagstukken/grootteorde.json` (29 vragen, met een eerste leerjaar), het aantal schatten is een
  stippenveld (L3 12–40, L4 20–80, L5–L6 40–120 stippen) dat na 3 seconden verdwijnt; de opties zijn de helft, de
  ronde schatting en het dubbel. Na het nakijken staan de stippen er weer. "Een tekening helpt hier" staat in tip 2
  bij 11 structuren (`inhoud/vraagstukken/zinnen.json`, `tekening`). Het aanzicht van rechts: het grondplan met een
  lege kolom rechts (rij per rij de hoogste toren); bij meer lege vakjes in één kolom staat ✔ of ✘ naast het vakje.
- **W8, buiten de opdracht:** tip 2 bij Vraagstukken zei "(in klok)" bij een aankomstuur: weg (één regel, in dezelfde
  lijn). De uitleg bij het aanzicht van voren valt weg bij 3 rijen in 80×24: issue #133.
- **W8, bronbestanden:** getallen-lezen-schrijven, cijferen, afronden-schatten en vraagstukken zijn af en staan nu in
  `werk/afgewerkt/`.
- **W8, nakijken door de ontwikkelaar:** de grootteorde (`inhoud/vraagstukken/grootteorde.json`), de structuren van de
  getallenrelaties per leerjaar (`inhoud/leerlijnen/wiskunde.getallen.plaatswaarde.json`, `relaties`) en de teksten
  "Een tekening helpt hier" (`inhoud/vraagstukken/zinnen.json`, `tekening`).
- **W9, kleine keuzes:** alles als soorten in bestaande onderwerpen (geen nieuw kern-id, geen menu-item, geen
  migratie). Breuk × breuk (`maal_raster`, L5–L6, bij Breuk van een getal): het rooster heeft zoveel rijen als de
  eerste noemer (≤ 6) en kolommen als de tweede (≤ 8); links van de stippellijn is de tweede breuk, het kind kleurt
  de **bovenste** rijen (zo is er één juist antwoord); geen klad. Zelf een staafdiagram (`maken`, L4–L6, bij Tabellen
  en grafieken): alleen de diagrammen met labels van 2 tekens (de dagen, de teams), 8 vakjes hoog, één vakje = één
  streepje van de as; het rooster tekent dan 3 tekens per vakje met de labels eronder. Figuurpatronen (`figuur`, bij
  de Getallenlijn naast de getallenpatronen, vanaf L4): figuur 1–3 op het rooster, figuur 4 kleuren rechts van de
  stippellijn, onderaan tegen de lijn; L4 toren en hoek, L5+ ook trap en vierkant (nieuw bestand
  `kern/wiskunde/figuurpatronen.py`, parameter `figuren`). Verschuiven (L4+, L5+ ook schuin): de twee figuren raken
  elkaar nooit, de cursor begint op de figuur. Kans-experiment (`experiment`, L5+): 3 zakken van 5 knikkers, 20 keer
  trekken met terugleggen, de turven boven de keuzes; alleen vragen waar de echte zak ook duidelijk de
  waarschijnlijkste is (meer dan 3 keer zo waarschijnlijk). Een klein rooster (≤ 7 rijen) zet de melding bovenaan
  naast het rooster, zodat ze niet afgeknipt wordt.
- **W9, bronbestanden:** tabellen-grafieken, kans, spiegelen-symmetrie, patronen en bewerkingen-breuken zijn af en
  staan nu in `werk/afgewerkt/`.

## Waarom
De 42 werkbestanden (van 4/12, uit het leerplan Op.stap; de ontwikkelaar stak er veel werk in) vragen elk om oefeningen die
sterk overlappen, met samen 81 open vragen. Los gebouwd lukt dat niet tegen februari. Samen gelegd worden het
**8 bouwstenen** (één keer bouwen, overal gebruiken) en **9 clusters**. De bronbestanden blijven ongewijzigd in deze
map; een bestand gaat naar `werk/afgewerkt/` zodra zijn cluster gebouwd is.

## De kaart
```
WISKUNDE L3–L6
├─ BOUWSTENEN
│  ├─ B1 Keuze: een gewone meerkeuzevraag a/b/c/d ................................ bijna elk bestand
│  ├─ B2 Ordenlijst: getallen in volgorde zetten (pijltjes en muis) ............... ordenen, kommagetallen, negatief, hoeken
│  ├─ B3 Vergelijken met ≤ en ≥ ................................................... getallenas, kommagetallen, negatief
│  ├─ B4 Invultabel: een tabel met lege vakjes ..................................... verhoudingen, snelheid, geld
│  ├─ B5 Rasterveld: vakjes aanklikken op een rooster (bouwt op het honderdveld) ... spiegelen, breuk × breuk, staafdiagram,
│  │                                                                                  grondplan, figuurpatronen, omtrek
│  ├─ B6 Weergaven: grafieken, Venn-diagram, figuren en lijnen op het rooster
│  │     (alleen recht en 45°), een verticale schaal (thermometer, weegschaal) ..... grafieken, logica, figuren, temperatuur, massa
│  ├─ B7 Woorden-invoer: een getal in woorden typen en nakijken ..................... getallen lezen en schrijven
│  └─ B8 Het geheel zoeken (een vraagsoort) ......................................... breuken, procenten, korting
├─ C1 Getallen ............................... plaatswaarde · getallen-lezen-schrijven · kommagetallen · negatieve-getallen
│                                              · getallenas-ordenen · afronden-schatten · patronen · rekentaal
├─ C2 Rekenen met inzicht ..................... bewerkingen-begrip · handig-rekenen · hoofdrekenen-plus-min
│                                              · vermenigvuldigen-delen-uit-het-hoofd · tafels
├─ C3 Schatten en controleren ................. schattend-rekenen · cijferen (controle, foutenjager) · deelbaarheid
├─ C4 Breuken en procenten .................... breuken-begrip · bewerkingen-breuken · breuk-procent-kommagetal
│                                              · procent-van-een-getal · breuken.md
├─ C5 Meten ................................... lengte-oppervlakte-inhoud-volume · massa · temperatuur
│                                              · omtrek-oppervlakte-volume · schaal
├─ C6 Tijd, geld en snelheid .................. klok · tijdsduur-kalender · geld · snelheid
├─ C7 Meetkunde (alles op het rooster) ........ vlakke-figuren · lijnen-evenwijdig-loodrecht · hoeken · spiegelen-symmetrie
│                                              · ruimtefiguren · plaatsbepaling
├─ C8 Data, kans en logica (nieuw domein) ..... tabellen-grafieken · gemiddelde-mediaan · kans · logica-verzamelingen
└─ C9 Vraagstukken+ ........................... verhoudingen · vraagstukken (+ de vraagstukken uit massa, geld, procent)
```

## Niet op de computer (geschrapt, of alleen als beeld)
- Echt meten met lat, weegschaal of maatbeker; meten en tekenen met geodriehoek en passer.
- Figuren knippen en omleggen om een formule af te leiden; bouwen met echte blokjes; met echte dobbelstenen gooien
  (de computer simuleert het: alleen als beeld, zonder punten).
- Zelf een rekenverhaal vertellen, een definitie formuleren, "zeg waarom": wordt een keuzevraag.
- De digitale rekenmachine leren gebruiken; kijklijnen in 3D; schuine lijnen en cirkels tekenen.
- **L1–L2** ([getallen-tot-100](getallen-tot-100.md), [optellen-aftrekken-tot-100](optellen-aftrekken-tot-100.md) en
  de L1–L2-stukken van de andere bestanden): na de demo, vanaf maart.
- **Splitsbenen** ([splitsen](splitsen.md), geparkeerd 15/12): splitsen en aanvullen tot 10, 100, 1 000 en 1; komt
  later, met L1–L2 (de uitbreiding naar een groter publiek).

## Menu's (voorstel; de ontwikkelaar beslist)
Wiskunde krijgt **10 domeinen** (het maximum): Getallen · Hoofdrekenen · Cijferen · **Breuken** · **Procenten** ·
Meten · Tijd, geld en snelheid · Meetkunde · **Data, kans en logica** · Vraagstukken. Breuken en procenten is vol
(10 onderwerpen) en wordt twee domeinen. Elk domein blijft ≤ 10. Een onderwerp dat verhuist, houdt zijn kern-id
(bewaarde gegevens); de menu-ids worden vóór het verhuizen nagekeken op "Verder". Het hoofdmenu verandert niet.

## Per cluster: wat er komt en de vragen (met de aanbeveling)
Antwoord per cluster met "akkoord" of met wat anders. Waar de kaart afwijkt van het bronbestand, staat **anders:**.

### C1 Getallen
Komt: nieuw **Vergelijken en ordenen** (natuurlijke getallen, kommagetallen, negatieve getallen, breuk/%/komma door
elkaar; B2 + B3) · nieuw **Getallen lezen en schrijven** · nieuw **Patronen** · Plaatswaarde+, Getallenlijn+,
Afronden+.
| Vraag (bron) | Aanbeveling |
|---|---|
| Kommagetallen: eigen onderwerp? ([kommagetallen](../afgewerkt/wiskunde/kommagetallen.md)) | **anders:** tellen in tienden en splitsen als soorten in Getallenlijn en Plaatswaarde; vergelijken en ordenen in het nieuwe Vergelijken en ordenen |
| Negatieve getallen: eigen onderwerp? ([negatieve-getallen](../afgewerkt/wiskunde/negatieve-getallen.md)) | soorten in de Getallenlijn; vergelijken en ordenen in Vergelijken en ordenen |
| Ordenen: slepen of typen? ([getallenas-ordenen](../afgewerkt/wiskunde/getallenas-ordenen.md)) | beide in één codepad (B2: pijltjes of muis) |
| Voor en na: hier of in Rekentaal? | hier, als soort in de Getallenlijn (Rekentaal wordt geen eigen domein) |
| Woorden typen of kiezen? ([getallen-lezen-schrijven](../afgewerkt/wiskunde/getallen-lezen-schrijven.md)) | Makkelijk en Normaal kiezen, Moeilijk typen (B7) |
| Eigen onderwerp of soort in Plaatswaarde? | eigen onderwerp |
| Romeinse cijfers? | ja, alleen Moeilijk en Heel moeilijk |
| Herstructureren als soort? ([plaatswaarde](../afgewerkt/wiskunde/plaatswaarde.md)) | ja |
| L6 tot 10 miljard (11 cijfers)? | ja, met spaties per drie cijfers |
| Aantal schatten met een beeld dat verdwijnt ([afronden-schatten](../afgewerkt/wiskunde/afronden-schatten.md)) | ja, een stippenveld dat na enkele seconden verdwijnt, antwoord met keuze |
| Grootteorde: kennis van de wereld | een nagekeken lijst in `inhoud/` (Claude schrijft, de ontwikkelaar kijkt na) |
| Patronen: waar in het menu? ([patronen](../afgewerkt/wiskunde/patronen.md)) | in Getallen |
| Figuurpatronen met kleur | alleen vormen (■ □ ▲ ●), nooit alleen kleur |

### C2 Rekenen met inzicht
Komt: nieuw **Handig rekenen** · nieuw **Bewerkingen begrijpen** · leerlijnen bijgesteld (L3 tot 1 000, alle tafels
in L3, TE × TE, delen met rest, kommagetallen tot op 1 d).
| Vraag (bron) | Aanbeveling |
|---|---|
| Eén onderwerp Bewerkingen begrijpen? ([bewerkingen-begrip](../afgewerkt/wiskunde/bewerkingen-begrip.md)) | ja, in Hoofdrekenen |
| Een verhaal verzinnen | keuze uit 3 verhalen (nagekeken lijst) |
| Handig rekenen: eigen domein? ([handig-rekenen](../afgewerkt/wiskunde/handig-rekenen.md)) | **anders:** één nieuw onderwerp in Hoofdrekenen, de bestaande blijven |
| × 0,5 enz. van m1 naar L5? | ja |
| L3 terug naar tot 1 000? ([hoofdrekenen-plus-min](../afgewerkt/wiskunde/hoofdrekenen-plus-min.md)) | ja (een fout in de leerlijn) |
| "Welke manier is handig?" na het antwoord | ja, als keuzevraag (B1) |
| Alle tafels in L3? ([tafels](tafels.md)) | ja |
| Een tafelkaart in het rapport | na de demo (bij de rapporten voor leerlingen) |
| De rest bij hoofdrekenen ([vermenigvuldigen-delen](../afgewerkt/wiskunde/vermenigvuldigen-delen-uit-het-hoofd.md)) | hetzelfde restvak als bij de staartdeling |

### C3 Schatten en controleren
Komt: kale bewerkingen schatten (keuze), "genoeg geld?", **Foutenjager** in Cijferen (een uitgewerkte oefening met
één fout), de rest met een kenmerk.
| Vraag (bron) | Aanbeveling |
|---|---|
| Een rekenmachine in het programma? ([schattend-rekenen](../afgewerkt/wiskunde/schattend-rekenen.md)) | **anders:** nee (niet op de computer, zie hoger) |
| Schatten hier of in Hoofdrekenen? | in Schatten en controleren (Vraagstukken), één plaats |
| Kommagetallen bij × en : laten? ([cijferen](../afgewerkt/wiskunde/cijferen.md)) | laten, alleen vanaf Normaal |
| "Waar zit de fout?" in Cijferen | ja, het nieuwe onderwerp Foutenjager |
| 3 en 9 in L5 laten? ([deelbaarheid](../afgewerkt/wiskunde/deelbaarheid.md)) | laten |
| Rest met het kenmerk | ja, vanaf L4 |
| Negenproef: waar? | als tip bij de Foutenjager |

### C4 Breuken en procenten
Komt: onechte breuken, breuk als deling, breuken op de getallenlijn, het geheel zoeken (B8), paraat (60 s),
groeipercentage in L6, procent als factor, breuk × breuk met het rasterveld (B5), breuken gestapeld zoals op papier
([breuken.md](../afgewerkt/wiskunde/breuken.md), al gekozen 12/11).
| Vraag (bron) | Aanbeveling |
|---|---|
| Eerst de keuzes van breuken.md? ([breuken-begrip](../afgewerkt/wiskunde/breuken-begrip.md)) | ja, gestapeld komt mee in deze versie |
| Het geheel zoeken: nieuw onderwerp? | een soort in Herkennen, en in Procent van een getal |
| Leerlijn naar Op.stap? ([bewerkingen-breuken](../afgewerkt/wiskunde/bewerkingen-breuken.md)) | ja (ongelijknamig L4, × L5, : L6) |
| Rooster en strook | eerst de strook (breukbalk); breuk × breuk op het rasterveld |
| Paraat als snelrekenen? ([breuk-procent-kommagetal](../afgewerkt/wiskunde/breuk-procent-kommagetal.md)) | ja, 60 s en 20 sommen |
| Ordenen door elkaar | in Vergelijken en ordenen (C1) |
| Groeipercentage naar L6? ([procent-van-een-getal](../afgewerkt/wiskunde/procent-van-een-getal.md)) | ja |
| Relatief vergelijken: hier of bij Verhoudingen? | bij Verhoudingen (C9) |

### C5 Meten
Komt: nieuw **Meten in het echt** (referentiematen, eenheid en grootteorde kiezen) · nieuw **Aflezen**
(thermometer, weegschaal, maatbeker; B6) · eenhedentabel+ (t, mg, ha a ca, l ↔ dm³, oppervlakte vanaf L4) ·
Formules+ (ruit, regelmatige veelhoek, oppervlakte balk en kubus, cilinder) · Schaal vanaf L5.
| Vraag (bron) | Aanbeveling |
|---|---|
| Oppervlakte vanaf L4? ([lengte-oppervlakte-inhoud-volume](../afgewerkt/wiskunde/lengte-oppervlakte-inhoud-volume.md)) | ja, m², dm², cm² |
| Meten in het echt: nieuw onderwerp? | ja, met een nagekeken lijst |
| Landmaten en inhoud ↔ volume | als soorten in de tabel |
| t en mg ([massa](../afgewerkt/wiskunde/massa.md)) | t als stap vóór kg; mg na g |
| Bruto, netto, tarra | een soort hier en een vraagstukstructuur |
| Temperatuur: eigen onderwerp? ([temperatuur](../afgewerkt/wiskunde/temperatuur.md)) | **anders:** in het nieuwe Aflezen, samen met weegschaal en maatbeker |
| Formules afleiden door te knippen ([omtrek-oppervlakte-volume](../afgewerkt/wiskunde/omtrek-oppervlakte-volume.md)) | **anders:** niet (niet op de computer); de formule in woorden als keuzevraag |
| Oppervlakte en volume van ruimtefiguren: waar? | hier, in Formules |
| Schaal vanaf L5, zoeken in L6? ([schaal](../afgewerkt/wiskunde/schaal.md)) | ja |

### C6 Tijd, geld en snelheid
Komt: Klok+ (tot op 1 minuut in L3, dagdelen, de ankerstap) · nieuw **Kalender** · Geld+ (een bedrag met zo weinig
mogelijk stukken, winst en verlies) · Snelheid vanaf L5.
| Vraag (bron) | Aanbeveling |
|---|---|
| Ankerstap (half drie → 2:30 → "10 voor") ([klok](../afgewerkt/wiskunde/klok.md), [rekentaal](../afgewerkt/wiskunde/rekentaal.md)) | ja, als tip en als soort |
| Kalender als nieuw onderwerp? ([tijdsduur-kalender](../afgewerkt/wiskunde/tijdsduur-kalender.md)) | ja |
| Eeuwen en jaartallen | hier, in Kalender |
| De beurs als nieuw invoer-object? ([geld](../afgewerkt/wiskunde/geld.md)) | **anders:** de invultabel (B4): per munt of biljet hoeveel stuks |
| Winst, verlies, korting: waar? | hier; Korting en btw blijft bij Procenten |
| Snelheid ook in L5? ([snelheid](../afgewerkt/wiskunde/snelheid.md)) | ja, met ronde tijden |

### C7 Meetkunde
Komt: nieuw **Lijnen en figuren** (vlakke figuren, eigenschappen, wie ben ik, ∥ en ⊥, soorten hoeken) · nieuw
**Spiegelen** (B5) · nieuw **Ruimtefiguren** (benoemen, ribben en zijvlakken, aanzicht en grondplan, ontvouwing
van een kubus) · Schatkaart+ (assenstelsel vanaf L5, een route).
| Vraag (bron) | Aanbeveling |
|---|---|
| Figuren tekenen ([vlakke-figuren](../afgewerkt/wiskunde/vlakke-figuren.md)) | alleen op het rooster (rechte zijden, 45°); geen tkinter voor de demo |
| Tekenen vanuit eigenschappen | vervangen door "kies de figuur die past" |
| Schuine lijnen ([lijnen-evenwijdig-loodrecht](../afgewerkt/wiskunde/lijnen-evenwijdig-loodrecht.md)) | alleen horizontaal, verticaal, 45° |
| Lijnen: eigen onderwerp? | samen met figuren: Lijnen en figuren |
| De geodriehoek ([hoeken](../afgewerkt/wiskunde/hoeken.md)) | **anders:** niet (niet op de computer); hoeken vergelijken, ordenen en samenstellen wel |
| Rooster voor spiegelen ([spiegelen-symmetrie](../afgewerkt/wiskunde/spiegelen-symmetrie.md)) | **anders:** het rasterveld (B5, op het honderdveld), niet `rooster.py` |
| Draaien | alleen herkennen, niet tekenen |
| 3D tonen ([ruimtefiguren](../afgewerkt/wiskunde/ruimtefiguren.md)) | grondplannen met getallen en aanzichten op het rooster |
| Ontvouwingen | rasters van vierkantjes (kubus, balk) |
| Assenstelsel naar L5? ([plaatsbepaling](../afgewerkt/wiskunde/plaatsbepaling.md)) | ja |
| Kijklijnen en routes | routes ja; kijklijnen niet (3D) |

### C8 Data, kans en logica (nieuw domein)
Komt: nieuw **Tabellen en grafieken** (aflezen; een staafdiagram maken met B5) · nieuw **Gemiddelde en mediaan** ·
nieuw **Kans** · nieuw **Sorteren en logica** (Venn als beeld, antwoord met keuze).
| Vraag (bron) | Aanbeveling |
|---|---|
| Een nieuw domein? ([tabellen-grafieken](../afgewerkt/wiskunde/tabellen-grafieken.md)) | ja: **Data, kans en logica** (10de domein) |
| De gegevens | de machine maakt de getallen, een nagekeken lijst de onderwerpen (vervoer, weer, sport) |
| Eerlijk verdelen met blokjes ([gemiddelde-mediaan](../afgewerkt/wiskunde/gemiddelde-mediaan.md)) | als tip (een beeld), de oefening is het getal |
| Een gesimuleerd experiment ([kans](../afgewerkt/wiskunde/kans.md)) | ja, als beeld zonder punten |
| Logica: Meetkunde of Getallen? ([logica-verzamelingen](../afgewerkt/wiskunde/logica-verzamelingen.md)) | **anders:** in Data, kans en logica (sorteren = gegevens ordenen) |

### C9 Vraagstukken+
Komt: nieuw **Verhoudingen** (verhoudingstabel met B4, regel van drie, omgekeerd evenredig, relatief vergelijken) ·
nieuwe structuren (ongelijke verdeling, mengsels, intrest, dichtheid, groeipercentage, bruto/netto/tarra, winst en
verlies, gemiddelde) · overbodige gegevens en misleidende signaalwoorden.
| Vraag (bron) | Aanbeveling |
|---|---|
| Verhoudingen: waar? ([verhoudingen](../afgewerkt/wiskunde/verhoudingen.md)) | in Vraagstukken |
| De verhoudingstabel als invoer | de nieuwe invultabel (B4); `tabel.py` is alleen voor de eenhedentabel |
| Nieuwe structuren ([vraagstukken](../afgewerkt/wiskunde/vraagstukken.md)) | ja, eerst de structuren die uit de andere bestanden komen |
| Een heuristiek kiezen in "plannen" | alleen een tip ("Een tekening helpt hier") |

## Planning (9 weken; elke versie: eigen branch, PR naar `main`, het gewone bewijs)
| Week | Wat | Versie |
|---|---|---|
| 9–13 dec | deze kaart, `werk/` per vak, koers en plan herschreven; de antwoorden van de ontwikkelaar | docs |
| 14–20 dec | B1 Keuze, B3 ≤ ≥, B2 Ordenlijst; de menu-indeling | 0.46.0 |
| 21 dec–3 jan | C1 Getallen + de leerlijnen van C2 | 0.47.0 |
| 4–10 jan | C2 Handig rekenen, Bewerkingen begrijpen; C3 | 0.48.0 |
| 11–17 jan | B4 Invultabel, B8; C4; C9 Verhoudingen | 0.49.0 |
| 18–24 jan | C5 (met de verticale schaal) + C6 | 0.50.0 |
| 25–31 jan | B5 Rasterveld + B6 weergaven; C7 + C8; C9 structuren | 0.51.0 |
| 1–10 feb | **bevroren**: alleen fouten; volledige test, demo-gegevens, generale repetitie op de laptop van de ontwikkelaar | 0.52.x |
| ma 15 feb | de demo | |

**Snijlijn** als het krap wordt (in deze volgorde schrappen, nooit de stabiliteit): Ruimtefiguren, een staafdiagram
maken, Spiegelen (draaien en verschuiven), de kans-simulatie, getallen in woorden typen (kiezen blijft). Elke week
een tussenstand: op schema, of welke regel van de snijlijn sneuvelt.
