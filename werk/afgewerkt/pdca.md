# PDCA naar 1.0.0: elke module nagekeken en beschreven

**Status:** gebouwd: de modules 0–6 (0.99.1–0.99.7, therif0/leeravontuur#186–therif0/leeravontuur#198) en de
structuurkaart (therif0/leeravontuur#202). **Open:** het voorstel voor 1.0.0 (onderaan): de ontwikkelaar beslist · **Hoort
bij:** [autonoom.md](autonoom.md), issue therif0/leeravontuur#141

## Hervatten
- **Nu:** klaar tot het voorstel voor 1.0.0 (onderaan), dat wacht op de ontwikkelaar. Daarna kwamen nog 0.99.8 (Gemengd),
  0.99.9–0.99.14 (Frans in het Frans, #180) en 0.99.12 (Getallenkennis).
- Per module één PR (0.99.x, herstelversie, geen tag); 1.0.0 is de keuze van de ontwikkelaar.

## Wat en waarom
Dit is het **handleidingproject** uit CLAUDE.md: alle functies volledig getest en de handleiding voor kind, ouder en
coach in één keer herschreven. Taal en Frans zijn af (0.99.0); de handleiding toont nog de menu's van 0.19 en
84 onderwerpen staan in `NOG_TE_BESCHRIJVEN`.

## Werkwijze per module (Plan, Do, Check, Act)
1. **Plan:** een afvinkbare inventaris van de module: elk scherm, elk onderwerp × niveau × vorm, elke toets en
   klikzone, de spiekbrieven en denkfouten.
2. **Do:**
   - een tmux-tour op 80×24 met toetsen en muis (elk onderwerp minstens één vraag: juist, fout, tweede kans, F1,
     Tab, Leerstof);
   - steekproef op 120×40 en met `--ascii`;
   - op een kopie van echte gegevens (`fouten.log` mag niet groeien).
3. **Check:**
   - wat blokkeert (crash, verkeerd nakijken, onbruikbaar scherm): meteen oplossen in de module-branch;
   - de rest: een GitHub-issue;
   - de structuurkaart (`leeravontuur structuur/`, #176) voor de bestanden van de module bijwerken.
4. **Act:**
   - de handleidingpagina's van de module (wat het leert, keuzes, hoe, denkfouten; voor ouder én coach);
   - schermafdrukken opnieuw (`docs/tools/scenarios.py` → huidige menu's);
   - de ids van de module uit `NOG_TE_BESCHRIJVEN`;
   - de kleine issues van de module oplossen.
   - Bewijs: suite, aapjestest (lange bij code), `docs/tools/handleiding.py`, CI groen. Dan samenvoegen.

## Modules
| # | Module | Inhoud |
|---|---|---|
| 0 | Basis | starten, venster, kind kiezen, hoofdmenu (3 vakken), bediening, niveaus, werkwijze, reeks, punten; de "Let op"-melding weg |
| 1 | Wiskunde (1) | eenheden, hoofdrekenen, getallen, cijferen, breuken, procenten |
| 2 | Wiskunde (2) | tijd/geld/snelheid, meten, meetkunde, data, vraagstukken |
| 3 | Taal | 33 onderwerpen, nieuw deel 3 in de handleiding |
| 4 | Frans | 49 onderwerpen, nieuw deel 4 (met wat de Fransen anders zeggen) |
| 5 | De rest | Gemengd, Herhalen, snelrekenen, avatar en winkel, spiekbrieven, opties, ouderdeel, licentie, startargumenten, problemen oplossen |
| 6 | Eindverslag | wat er is, keuzes om na te kijken, top 5 om met het testkind te testen; voorstel 1.0.0 |

## Module 0 · de basis (0.99.1)
- [x] Inventaris: Venster, titel, Wie ben jij?, hoofdmenu (▶ Verder met Eerst herhalen, Herhalen, 3 vakken,
  Leerstof, avatar, winkel, Zeg het ons, Stoppen), vak › domein › onderwerp met toetsen, Hoe moeilijk?, het
  oefenscherm (Vraag, Klad, Tip, Leerstof, Maatje), F1, Tab, F3 Rustig, tweede kans, reeks, resultaat, F/G, punten.
- [x] tmux 80×24 (toetsen en muis), 120×40, `--ascii` (0 tekens buiten ASCII).
- [x] Opgelost: Hoeken toonde sinds 0.68 "Typ het woord" i.p.v. scherp, recht … (dubbele sleutel in HINTS, nu met
  een test op alle dicts in de kern); ▶ Verder "waar spreekt men frans?" → "Frans"; "1 seconden" → "1 seconde".
- [x] Issue: #185 (de hint "Kommagetal? … Negatief? …" ook waar dat niet kan).
- [x] Handleiding: het begin herschreven (hoofdmenu, toetsen per onderwerp, het oefenscherm, F1, F3, tweede kans);
  de "Let op"-melding vervangen door "Bezig". Schermafdrukken basis-* en werkwijze-* opnieuw;
  `docs/tools/scenarios.py` volgt de menu's van nu (wiskunde(), oefen(), OPNIEUW).

## Module 1 · Wiskunde 1 (0.99.2)
- [x] Inventaris: Getallen (4), Hoofdrekenen (6, waarvan Gemengd alleen T/Z), Cijferen (4), Breuken (6), Procenten
  (4), Meten-omzetten (7, met H = tabel-oefening); per onderwerp de soorten vragen per leerjaar (steekproef uit de kern).
- [x] Steekproef 300 vragen per onderwerp × leerjaar: geen crash, geen vraag met twee juiste antwoorden.
- [x] Schermafdrukken van de 6 pagina's opnieuw en bekeken (tmux 80×24); staartdeling Makkelijk nagekeken in tmux.
- [x] Opgelost:
  - cijferen op 80×24: de tip (F1) toonde maar één rij ("… schrijf 3 en"); nu wijkt de Leerstof als een open tip
    niet past, zoals bij de uitleg (ook bij een gewone vraag);
  - breuken: de balken toonden 2/8 als 1/4 (vergelijken, gelijknamig optellen); "Vereenvoudig: 97/100 = 97/100"
    weg; "Vergelijk de tellers: 2 = 2, dus …";
  - het maatje zei "Bijna!" bij elk fout antwoord (ook 1 voor 2 000 030): nu "Kop op!".
- [x] Handleiding: de 6 pagina's (Waar, F1, de toetsen, de volgorde van het menu, Leerstof, de vragen van nu,
  Meten met H, staartdeling per niveau, snel rekenen met T/Z).

## Module 2 · Wiskunde 2 (0.99.3)
- [x] Inventaris: Tijd, geld en snelheid (4: De klok, Tijd, Geld, Snelheid), Meetkunde (5: Schatkaart, Hoeken,
  Schaal, Spiegelen, Figuren), Data (3), Vraagstukken (4, met Verhoudingen), en in Meten: Oppervlakte en omtrek,
  Formules en Meten in het echt (in Maten gemengd).
- [x] Steekproef 300 vragen per onderwerp × leerjaar: geen crash, geen vraag met twee juiste antwoorden, geen juist
  antwoord dat fout telt.
- [x] Een sweep van alle Wiskunde-onderwerpen op 80×24 (F1 drie keer, dan een fout antwoord) + tmux 80×24 van de 19
  schermen van deze module (vraag, tip, tweede kans, uitleg).
- [x] Opgelost:
  - de open tip paste niet op 80×24 onder een hoog model (de klok, het Venndiagram, grafieken, de schatkaart): nu
    geven de lege rijen en de hint plaats, nooit de vraag;
  - na het nakijken: bij "Zet de klok" stond onder de klok een vak met alleen "…"; nu staat de uitleg naast de klok,
    of krijgt ze de rijen die ze nodig heeft; past ze nergens helemaal, dan waar het meeste te lezen is;
  - vraagstukken: "dus 800 000 cm = 8 km km", "0,5 kg kg", "12 m² m²" (de eenheid twee keer);
  - "Het juiste antwoord is 180 °" → "180°";
  - "In een zak zitten 1 groene knikker" → "zit";
  - de tip bij Kan dat kloppen? noemde "4 × € 2,95" ook als dat niet in de vraag stond;
  - het klad van een vraagstuk op 80×24 hield na 27 tekens op met typen ("16.25 u - 1 u 25 min = 15." → "Dit kan ik
    niet lezen"); nu mag een regel altijd 48 tekens hebben en schuift ze;
  - de leerstof van Formules: "kubus opp = 6 × z × z" brak af op 80×24 (de laatste z op een eigen regel);
  - het werktuig voor schermafdrukken: start met `--ascii`, kiest echt Moeilijk of Heel moeilijk, en leest het
    verhaal van een vraagstuk zonder het Maatje ernaast.
- [x] Issue: #189 (een lange uitleg onder een hoog model blijft op 80×24 soms 1 à 3 rijen te kort).
- [x] Handleiding: Tijd, geld en snelheid, Meetkunde en Vraagstukken in de volgorde van de menu's (Waar, F1, de
  toetsen, Leerstof); nieuwe pagina Data, kans en logica; Oppervlakte en omtrek, Formules en Meten in het echt bij
  Meten; Snelheid en Schaal vanaf het 5de (stond 6de); macOS weg (niet meer ondersteund); 36 soorten vragen met
  een leesbare naam in de tabellen. Schermafdrukken met de menunummers van nu en voor de nieuwe onderwerpen.

## Module 3 · Taal (0.99.4)
- [x] Inventaris: Zinsontleding (5), Werkwoordspelling (6), Woordsoorten (1), Spelling (10), Woordenschat (6),
  Begrijpend lezen (3): 31 onderwerpen.
- [x] Steekproef 300 vragen per onderwerp × leerjaar: geen crash, geen vraag met twee juiste antwoorden; de kleinste
  voorraad is 12 verschillende vragen, een reeks van 10 herhaalt dus nooit.
- [x] tmux 80×24 van alle 31 onderwerpen (vraag, F1, fout antwoord, tweede kans, uitleg) + een sweep met
  willekeurige toetsen (31 onderwerpen × 4 leerjaren): geen crash, geen afgeknipte melding meer.
- [x] Opgelost:
  - een melding in de Taal-vakken kreeg hoogstens 2 regels: "Stel de vraag nog eens: … Komt er geen antwoord, druk
    dan N." verloor de laatste regel (1 op 10 van die meldingen); nu 3 regels (wordt het vak te hoog, dan gaat eerst
    de hint weg);
  - twee denkfouten van Zinsdelen korter, zodat ze altijd passen ("De pv is een werkwoord en staat niet altijd
    vooraan. …"; de vraag naar het gezegde);
  - de leerstof van Werkwoordspelling, Zinsontleding en Woordsoorten: een zin over twee regels brak op 80×24 nog
    eens af ("Ze / staan voor een / zelfstandig naamwoord"); nu passen de regels.
- [x] Handleiding Deel 2: Taal: een pagina per domein (Waar, F1, de toetsen, Leerstof), de automatische tabellen,
  15 schermafdrukken; de 28 Taal-ids uit `NOG_TE_BESCHRIJVEN`. De generator kent nu de Taal-parameters en -soorten,
  filtert de gedeelde spellingdenkfouten per onderwerp, toont een lijst die al op de pagina staat maar één keer, en
  laat "stap voor stap" weg waar het niets doet (Spelling, behalve lettergreep en eindletters).
- [x] Bewijs: volledige suite, lange aapjestest, Gemengd; PR #192, samengevoegd.

## Module 4 · Frans (0.99.5)
- [x] Inventaris: Woordenschat (10), Lidwoorden en naamwoorden (5 + Gemengd), Werkwoorden (9 + Gemengd),
  Voornaamwoorden (6 + Gemengd), Zinnen en vragen (5 + Gemengd), Lezen en vertalen (4 + Gemengd), Cultuur (3 +
  Gemengd), Van buiten leren (7), Door elkaar (2): 49 onderwerpen, 57 menu-items.
- [x] Steekproef 300 vragen per onderwerp × leerjaar: geen crash, geen vraag met twee juiste antwoorden; de kleinste
  voorraad is 12 verschillende vragen.
- [x] tmux 80×24 van alle 57 menu-items (vraag, F1, fout antwoord, tweede kans, uitleg): geen crash, geen afgeknipte
  tekst; 11 schermafdrukken nagekeken.
- [x] Opgelost: De getallen tot 100 toonde onder "Welk getal is …?" de hint van Wiskunde ("Kommagetal? … Negatief?
  …"); nu "Typ het getal in cijfers, bv. 47, en druk Enter." (test: `tests/test_pdca_frans.py`).
- [x] Handleiding Deel 3: Frans: een pagina per domein, Frans typen, Belgisch Frans tegenover Frankrijk, Mijn eigen
  tekst; de 49 Frans-ids uit `NOG_TE_BESCHRIJVEN` (de lijst is nu leeg). De generator gebruikt de Frans-namen van de
  niveaus in de kolommen, leesbare namen voor alle Frans-parameters en -soorten, toont een soort die meer keer in de
  lijst staat (vaker gevraagd) maar één keer, en laat de rij "soorten vragen" weg bij een onderwerp met één soort.
- [x] Bewijs: volledige suite (1547 OK), lange aapjestest (17 OK), Gemengd (OK); PR, samenvoegen als de CI groen is.

## Module 5 · De rest (0.99.6)
- [x] Inventaris: Herhalen (Mijn herhaalvragen, Gemengd oefenen: kind kiest, vast, één keer), Snelrekenen (bij
  Hoofdrekenen: Optellen en aftrekken, Tafels, Gemengd; T en Z), Leerstof (vak › domein › brief), Mijn avatar (W, K,
  L, gezichtjes, pakje), Winkel (8 soorten, Versieringen met 4 lagen, kopen met een rekenvraag), Zeg het ons, het
  ouderdeel (8 keuzes: Rapporten, Antwoorden, Kinderen met Weergave/slot/Gemengd, Punten, Wachtwoord en ouderpin,
  Opmerkingen, Eigen inhoud, Sluiten; Licentie staat uit), startargumenten (`--help` = de tabel), problemen
  oplossen (slot, reservekopieën, foutenlogboek).
- [x] tmux 80×24 van al die schermen, steekproef op 120×40 en met `--ascii`.
- [x] Opgelost (blokkerend): **Gemengd oefenen** op 80×24: de lijst met drie vakken was langer dan het scherm, de
  thema's van Frans waren niet te zien of te kiezen en de lijst schreef over de voetregel. `Scherm.afvink` scrolt nu
  mee met ▲/▼ meer (ook de lijst van de ouder). Tests: `tests/test_gemengd.py` (falen zonder de oplossing).
- [x] Opgelost: Winkel "Aura's 1 items" → "1 item" (`tests/test_winkel.py`).
- [x] #185: de hint onder een getal per onderwerp en leerjaar (`kern/werkwijze.getal_soorten`: een vaste steekproef
  van 200 vragen, gelijk aan 3000; hoogstens 0,1 s bij de eerste vraag van een onderwerp). Tests:
  `tests/test_pdca_frans.py`.
- [x] Handleiding: herhalen.md (+ Gemengd oefenen), snelrekenen.md, avatar-en-winkel.md (+ Schermkleuren),
  spiekbrieven.md, opties.md (= Weergave), ouderdeel.md (8 keuzes, Antwoorden, Stoppen op slot, ouderpin, Eigen
  inhoud, Licentie), problemen-oplossen.md (slot na een crash, Weergave); de "Bezig"-melding in de README weg.
  33 schermafdrukken opnieuw (3 nieuw: herhalen-vraag, herhalen-gemengd, ouder-antwoorden); de thema-beelden
  gingen naar het verkeerde domein (5 → 4, Breuken).
- [x] Bewijs: volledige suite (1553 tests OK), lange aapjestest (17 OK), Gemengd-aapjes OK, `--controleer` OK; PR, samenvoegen als de CI groen is.

## Module 6 · Eindverslag (0.99.7)
**Deel 1: de kleine issues uit de PDCA**
- [x] #187: onder "Zo kan het" stond dezelfde berekening nog eens in het waarom (breuken, splitsen, optellen tot een
  tiental, de klok, breuk van). Eén regel in de kern (`Onderwerp.waarom_na`): een uitlegregel valt weg als haar
  begin "a = b" al in de stappen staat, ook als ze anders eindigt ("= 4/3" tegenover "= 1 1/3").
- [x] #191: de tijd "(4 s)" breekt niet meer alleen af (`terminal/tekst.py`, harde spaties); ei/ij en au/ou zeggen
  niet meer twee keer "woordbeeld" ("hout: met ou. Kijk er goed naar en schrijf het een paar keer.").
- [x] #189: de uitleg na het nakijken scrolt (PgUp, PgDn, het wiel, een klik op ▲▼ PgUp PgDn in de rand) in plaats
  van te eindigen op "…". Naast een hoog model staat ze alleen nog als ze daar helemaal past (of als het vak eronder
  minder dan 3 rijen heeft); anders in het vak eronder, dat scrolt. Na het nakijken gaat het scrollen van de uitleg
  vóór dat van de Leerstof.
- [x] Tests: `tests/test_pdca_herstel.py` (8, falen zonder de oplossingen); tmux 80×24: breuken (geen dubbele som),
  ei/ij (één keer woordbeeld, de tijd op de regel van de kop).
- [x] Handleiding: `PgUp` `PgDn` en het muiswiel voor een lange uitleg (README, de toetsen en "Fout"); de testlijst
  van de ouder volgt de menu's van nu (Frans, Gemengd, de winkel, het ouderdeel met 8 keuzes).
- [x] Bewijs: volledige suite (1561 tests OK), lange aapjestest (17 OK), `--controleer` OK, tmux 80×24 (Breuken optellen, ei/ij). PR, samenvoegen als de CI groen is: na #197.

**Deel 2: het verslag**

*Wat er is (0.99.7)*
- **119 onderwerpen** voor het 3de tot het 6de leerjaar: Wiskunde 42 (10 domeinen), Taal 28 (6), Frans 49 (9). Elk
  met een leerlijn per leerjaar, de vaste werkwijze (lees, klad, antwoord; F1-tips, dan de Leerstof; één tweede
  kans), denkfouten, een reeks van 10 en vrij oefenen.
- Rond de vakken: ▶ Verder, Herhalen (de herhaalbak en Gemengd oefenen), snelrekenen (T en Z), de Leerstof, Mijn
  avatar en de winkel, Zeg het ons, het ouderdeel (8 keuzes) en Stoppen op slot.
- **De handleiding is af:** 35 pagina's (deel 1 Wiskunde, deel 2 Taal, deel 3 Frans en de rest), 167
  schermafdrukken, `NOG_TE_BESCHRIJVEN` is leeg. De testlijst van de ouder ([docs/testlijst.md](../../docs/testlijst.md))
  volgt de menu's van nu.
- **Getest:** de volledige suite, de lange aapjestest, en de CI op Linux en Windows (Python 3.10 en 3.14) met de
  Windows-uitgave.

*Wat de PDCA deed (7 pull requests: #186, #188, #190, #192, #196, #197 en deze)*
- Elk onderwerp × leerjaar: een steekproef van 300 vragen (geen crash, geen vraag met twee juiste antwoorden, geen
  juist antwoord dat fout telt) en elk menu-item in tmux op 80×24 (vraag, F1, fout, tweede kans, uitleg).
- **Wat het kind zou merken, meteen opgelost:** Gemengd oefenen was op 80×24 niet te gebruiken voor Frans; de tip bij
  cijferen was één rij; de breukbalk toonde 2/8 als 1/4; "8 km km"; het klad van een vraagstuk stopte na 27 tekens;
  de hint van Hoeken was weg; meldingen in Taal verloren hun laatste regel.
- **Kleine dingen, nu ook opgelost:** #185 (de hint per onderwerp), #187, #189, #191, "1 items", "1 seconden".
- Wat buiten de PDCA viel, staat als issue (hieronder).

*Keuzes om na te kijken (de ontwikkelaar)*
1. Teksten die Claude koos: "Kop op!" (het maatje na een fout), "Typ het getal en druk Enter." (#185), de tip bij
   Schatten ("€ 2,95 is ongeveer € 3"), "Kijk er goed naar en schrijf het een paar keer." (ei/ij).
2. Na het nakijken scrolt de uitleg vóór de Leerstof (#189): zo leest het kind eerst wat er misging.
3. Een melding in Taal krijgt 3 regels, in Vraagstukken 2 (smallere vakken).
4. De lijsten (zinnen, woorden, teksten van Taal en Frans): elk nagekeken door een tweede agent, maar nog niet door
   een mens. De bronnen staan per PR; #161 vergelijkt de Franse woorden met Bijlage 1.
5. De oude open vragen: #145 (W9), #158 (te weinig kaartjes in het 3de), de merci-lijst.

*Top 5 om met het testkind te testen (± 10 minuten elk)*
1. **Frans › Woordenschat** (een thema naar keuze, een reeks): typt hij de accenten vlot (toetsenbord, snelcode of
   klik)? Is "Bijna!" bij een vergeten accent duidelijk?
2. **Taal › Werkwoordspelling › Verleden tijd: zwakke werkwoorden:** de stappen (de stam, 't kofschip): helpen ze, of wil hij meteen typen
   (Tab)?
3. **Herhalen › Gemengd oefenen** met Wiskunde, Taal en Frans: is een reeks van 20 door elkaar te lang?
4. **Taal › Begrijpend lezen › Teksten lezen** (5de): is de tekst te lang voor één scherm, zijn de vragen te doen?
5. **Wiskunde › Breuken › Optellen en aftrekken** en **Cijferen › Staartdeling** in een klein venster: het klad, de
   tweede kans en de uitleg (die nu scrolt).
Wat hij zegt, komt in `feedback.txt` (Zeg het ons) of in een issue; een fout die hij merkt, gaat voor.

*Wat nog open is (geen van alle nodig voor 1.0.0)*
- Geparkeerd (nieuwe functies): #142 Taal L1–L2, #143 luisteren en dictee, #144 vrij schrijven, #157, #168, #128,
  #179, #95 (kaders).
- Na de PDCA: #180 (Frans in het Frans), eerst een werkbestand en een voorstel.
- Documenten: #176 de structuurkaart (de volgende stap, alleen documenten).
- Wacht op de ontwikkelaar: #193 splitsoefeningen, #194 hervatten (1.1.0), #195 Windows voor scholen, #145, #161.

*Voorstel 1.0.0 (de ontwikkelaar beslist)*
- **Aanbeveling:** 1.0.0 = 0.99.7, zonder nieuwe functies, nadat (1) de ontwikkelaar de testlijst doorliep, (2) het testkind de
  top 5 probeerde en (3) de structuurkaart (#176) bij is. Een fout uit (1) of (2) wordt eerst een 0.99.x.
- **Bij "actie":** VERSIE 1.0.0, in de CHANGELOG "1.0.0" met een korte samenvatting van 0.99.0–0.99.x, in de README
  "bèta" weg, `docs/koers.md` bij (1.0.0 ✔, daarna 1.1.0 tot de demo); een PR, samenvoegen bij groene CI. Daarna de
  tag `v1.0.0` en de release met `tags_en_releases.sh` (de ontwikkelaar) en de mijlpaal 1.0.0 dicht.
- **Daarna (1.1.0, tot de demo):** #194 hervatten na een onverwacht einde, #180, wat de testlijst en het testkind vinden;
  de laatste twee weken vóór de demo niets nieuws.

## Keuzes (Claude)
- De structuurkaart (#176) wordt niet per module bijgewerkt maar één keer op het einde (module 6): elke module
  verandert regelnummers en de kaart zou telkens weer verouderen. Met een eenmalig script in de kladmap, niet in de
  repo (de ontwikkelaar wil geen onderhoudsscript).
- Eén PR per module, zodat de ontwikkelaar per stuk kan nalezen.
- Geen nieuwe functies in de PDCA; wat ontbreekt, wordt een issue.
- Na de PDCA: #180 (Frans in het Frans), eerst een werkbestand en een voorstel.
