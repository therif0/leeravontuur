# Leeravontuur

**Jij en de leerstof.** Elke oefening een stap verder in je avontuur, zonder afleiding.
Een leerprogramma van Solve It Now.

Leeravontuur is een leerprogramma in de terminal voor kinderen in Vlaanderen. Het werkt op Windows en Linux,
is licht en kan ook met de muis bediend worden. Het groeit stap voor stap uit tot rekenen, taal en Frans
(zie [het plan](docs/plan.md)).

**Wat er nu in zit (versie 0.99.16, bèta):**
- **Windows:** bij de release staat een zip met `Leeravontuur.exe`. Uitpakken en starten; Python hoef je niet te installeren.
- **Mijn avatar:** combineer gezichtstekens, kleding en handvoorwerpen; spaar voor sterrenbeeldschmink,
  een aurora-aura of de komeetkroon.
- **Zo vind je alles:** Wiskunde › een domein (Getallen, Hoofdrekenen, Cijferen, Breuken, Procenten, Meten,
  Tijd, geld en snelheid, Meetkunde, Vraagstukken) › een onderwerp. Bij elk onderwerp: **Enter** = een reeks van
  10, **V** = vrij oefenen, **S** = leerstof, en waar het kan **T** = 60 seconden, **Z** = 20 sommen en
  **H** = tabel-oefening. Onderaan staat welke toetsen er zijn; je kunt er ook op klikken. Onderaan elk domein
  staat **Gemengd**: de onderwerpen van dat domein door elkaar.
- **Eenheden omzetten:** lengte (km … mm), massa (t … mg), inhoud (hl … ml), oppervlakte (m², dm², cm² vanaf het
  4de leerjaar; km² … mm², ha, a, ca vanaf het 5de) en volume (m³, dm³, cm³ en de liter; vanaf het 6de), of alles
  **door elkaar**
  - **Maten gemengd** (0.50) zet er af en toe een vraag uit het echte leven tussen: een **thermometer, maatbeker of
    weegschaal aflezen**, schatten (hoe zwaar is een appel?), de juiste eenheid kiezen, en bruto, netto en tarra
  - **Vrij oefenen:** zoveel vragen als je wil, met een tip (**F1**) en uitleg na elk antwoord.
  - **Reeks van 10:** daarna je score en uitleg bij elke fout. Het programma herkent typische denkfouten,
    bv. *"je schoof de komma de verkeerde kant op"*.
  - **Tabel-oefening:** je vult de eenhedentabel in, één cijfer per vakje.
    - Met `Tab`, de pijltjes of een **muisklik** ga je naar een vakje.
    - Met `,` (of een klik op de rand tussen twee vakjes) zet je zelf de komma, en je ziet meteen wat je afleest.
    - Met `r` draai je de typrichting om.
    - Bij oppervlakte heeft elke eenheid 2 vakjes, bij volume 3; ha, a, ca en de liters staan eronder.
  - **Leerstof** met uitleg en voorbeelden.
- **Elke oefening op dezelfde manier:** lees de vraag, reken in het **klad** (`Tab`; elke regel wordt meteen
  nagekeken), typ je antwoord. **F1** geeft telkens een volgende tip (nooit het antwoord), na de laatste tip
  opent F1 de **leerstof** bij het juiste kopje (Esc = terug naar je vraag), een fout antwoord krijgt een
  **tweede kans**, en na het nakijken staat "Zo kan het:" in klad-regels, met je eigen klad ernaast (! = daar
  week je af).
- **Hoofdrekenen:** maal- en deeltafels, optellen en aftrekken, × en : met 10/100/1000, verdubbelen en halveren,
  en **slim × en : met splitsen** (`91 : 7 = 70 : 7 + 21 : 7`, `99 × 6 = 100 × 6 − 6`; met verplicht klad)
  - elke uitleg toont een strategie stap voor stap (compenseren, splitsen, × 9 = × 10 − 1 …)
  - herkent denkfouten (bv. *"bij compenseren moest je 1 aftrekken, je deed het omgekeerd"*)
  - vanaf het 1ste middelbaar ook met negatieve getallen
  - rekenen met inzicht (0.48), door elkaar met de andere vragen: delen met rest (`29 : 4 = 7 r 1`), de
    rekenvolgorde (vanaf het 5de met haakjes), som, verschil, product en quotiënt, welke bewerking past bij een
    verhaal, schakelen (`4 × 17 × 25`), het verschil blijft gelijk (`83 − 29 = 84 − 30`), `× 5 = × 10 : 2`,
    `× 0,5 = : 2`, en "welke berekening geeft hetzelfde?"
- **Getallen:** plaatswaarde (E, T, H … t, h, d; sinds 0.47 ook getallen lezen en schrijven in woorden, miljoenen
  en miljarden, herstructureren en Romeinse cijfers; sinds 0.53 getallenrelaties zoals "7 500 is … keer 2 500" en
  "7 500 is 5 H minder dan …", de spin rond één getal, en op Moeilijk een getal in woorden typen), **getallenkennis** (sinds 0.99.12 apart
  te oefenen: alleen die getallenrelaties en de spin), afronden, deelbaarheid (kenmerken, delers; vanaf het 6de
  ook priemgetallen, ggd en kgv) en de **getallenlijn**:
  - aflezen bij een pijl, sprongen (plus = naar rechts, min = naar links), een thermometer met negatieve getallen
  - vergelijken en ordenen (0.46): <, >, =, vanaf het 4de ook ≤ en ≥; het grootste of kleinste kiezen met a, b, c
    of d; getallen in volgorde zetten met de pijltjes of de muis
  - tellen (0.47): getallenrijen en patronen (× 2, een sprong die groeit), net vóór en net na, de afstand tussen
    twee getallen (ook over 0); sinds 0.54 (vanaf het 4de) figuurpatronen: kleur figuur 4 op het rooster
  - vanaf het 5de breuken, kommagetallen en procenten door elkaar vergelijken en ordenen (0.49)
  - **aanduiden**: zet de pijl met `←` `→` of een muisklik op het juiste streepje; ligt het getal tussen twee
    streepjes, dan **zoom je in** met `+` of het scrollwiel (en terug met `−`)
- **Cijferen** onder elkaar in een rooster: optellen, aftrekken en vermenigvuldigen (ook met 2 cijfers en
  kommagetallen)
  - je typt van rechts naar links; bovenaan is een **onthouden-rij**; `Tab` gaat naar de volgende rij
  - met **F1** krijg je **hulp bij het vakje** waar je staat (bv. *"7 + 5 = 12: schrijf 2 en onthoud 1"*)
  - met `p` staan de **plaatswaarden** (E T H D TD … , t h d) boven de kolommen; het programma onthoudt dat per
    kind (de ouder kan het ook aanzetten bij Weergave)
  - herkent denkfouten: onthouden vergeten, de kleinste van de grootste afgetrokken, de tweede rij niet
    opgeschoven, de komma op de verkeerde plaats
  - **Foutenjager** (0.48), tussen de gewone vragen van optellen en aftrekken: een uitgewerkte som van een ander kind
    met één fout; in welke kolom ging het mis? Sinds 0.53 ook bij × en : (in welke regel ging het mis?), met de
    negenproef als tip
  - **vermenigvuldigen op Makkelijk:** rij 2 schuift vanzelf een plaats op (de 0 staat er al), onder het rooster
    staat de aanpak, en wie naar de uitkomst gaat, krijgt de onthouden-rij nagekeken (een fout cijfer in het rood);
    **op Makkelijk en Normaal** zegt F1 het als een rij die je al afwerkte een redeneringsfout heeft
  - **staartdeling stap voor stap**: deel, vermenigvuldig, trek af, haal neer; de staartdeling groeit mee. Op
    **Makkelijk** het stappenplan (de vraag per stap); vanaf **Normaal** alleen de soort stap ("deel", "maal" …) en je
    typt in de staartdeling zelf; neer = spatie. Op **Moeilijk** en **Heel moeilijk** schrijf je alles zelf, zoals op
    papier (pijltjes, Tab = volgende regel, `,` = komma), en Enter kijkt na: is het fout, dan zie je waar je eerste fout
    zit. Een stippellijn toont welk cijfer naar beneden kwam
- **Breuken** met de **breukbalk**: de noemer bepaalt in hoeveel stukken de balk verdeeld is (`↑` `↓`), met
  `←` `→` en spatie (of een klik) arceer je stukken, met `v` voeg je stukken samen (vereenvoudigen)
  - herkennen en arceren, gelijkwaardige breuken en vereenvoudigen, vergelijken (`<` `>` `=`), optellen en
    aftrekken (gelijknamig maken), een breuk van een getal (bolletjes in groepjes), × en :, breuk ↔ kommagetal
  - herkent denkfouten: tellers én noemers opgeteld (1/2 + 1/3 = 2/5), niet volledig vereenvoudigd,
    "grotere noemer = grotere breuk", teller en noemer omgewisseld …
  - na een fout tonen balken onder elkaar waarom (bv. 1/2 = 3/6 en 1/3 = 2/6)
  - sinds 0.49 **zoals op papier** (de teller boven de streep, het antwoord in twee vakjes), en ook: het geheel
    zoeken, een breuk op de getallenlijn, onechte breuken en gemengde getallen, een breuk als deling, ongelijknamig
    optellen, een breuk maal of gedeeld door een breuk; sinds 0.54 (5de en 6de) breuk × breuk op het rooster:
    kleur 2/3 van de 3/4 en zie dat het 6 van de 12 vakjes zijn
- **Procenten** (vanaf het 5de leerjaar):
  - het **honderdveld**: aflezen en zelf kleuren (spatie, `r` voor een hele rij, of met de muis)
  - procent ↔ breuk ↔ kommagetal, procent van een getal met de **procentstrook** en een slimme strategie
    (*"10 % = 8, dus 20 % = 16"*), het geheel zoeken (25 % is 12), en vanaf het 6de **korting en btw**, stijging
    en daling; de getallen die je paraat moet kennen (1/4 = 25 % = 0,25) ook als snelrekenen
  - herkent denkfouten: het percentage als antwoord, alleen de korting berekend, de korting opgeteld …
- **Tijd, geld en snelheid:**
  - **de klok**: een echte wijzerklok in een eigen venster (of in de terminal) lezen en de wijzers zetten, tijden in woorden ("vijf voor half vier"), 24 uur (antwoorden op een digitaal klokje),
    later en vroeger; herkent o.a. "half vier gelezen als 4.30"; sinds 0.50 ook de dagdelen ('s morgens, 's avonds …) en
    de ankerstap (bij "vijf voor vier" tel je vanaf 4.00 u)
  - tijd: u, min en s omrekenen, *"135 min = ? u ? min"* (typ `2 u 15 min`), tijdsduur en aankomstuur
    (typ `11.15`); herkent *"je rekende met 100 in plaats van 60"*
  - de kalender (0.50): welke dag is het over 10 dagen, hoeveel dagen tot …, in welke eeuw (vanaf het 5de)
  - geld: euro en cent, wisselgeld, wat je samen betaalt; sinds 0.50 een bedrag met zo weinig mogelijk biljetten en
    munten (in een tabel), en vanaf het 5de winst en verlies
  - snelheid (vanaf het 5de): afstand = snelheid × tijd, en km/u ↔ m/s in het 1ste middelbaar
- **Meetkunde:**
  - oppervlakte en omtrek op een **cm²-rooster** (tel de vakjes en de randjes; ook halve vakjes bij een driehoek)
  - **formules** voor rechthoek, vierkant, driehoek, parallellogram, trapezium, cirkel en het volume van balk en
    kubus, met de formule ingevuld in de uitleg; sinds 0.50 ook de ruit, de regelmatige veelhoek, de oppervlakte van
    balk en kubus, het volume van een cilinder en "hoe bereken je …?" (de formule in woorden kiezen)
  - **hoeken** benoemen bij een tekening of een aantal graden, de derde hoek van een driehoek (6de); sinds 0.52 al
    vanaf het 3de: kleiner, even groot of groter dan een rechte hoek, hoeken samenstellen, en vanaf het 4de hoeken
    ordenen en samenstellen in graden
  - **schatkaart**: lees de coördinaat af (`C4`) of zet een kruisje met de pijltjes of de muis; sinds 0.51 vanaf het
    5de ook een assenstelsel met negatieve getallen; sinds 0.52 ook een route volgen (start bij S, ga 3 naar rechts
    en 2 omhoog)
  - **schaal** (vanaf het 5de): 1 : 1000, van de kaart naar het echt en terug; de schaal zoeken in het 6de
  - **spiegelen** (0.51): kleur het spiegelbeeld op een rooster van vakjes (pijltjes en spatie, of klikken), is de
    figuur symmetrisch, hoeveel symmetrieassen, en vanaf het 5de draaien (een kwartslag, een halve draai); sinds
    0.54 (vanaf het 4de) verschuiven: zoveel vakjes naar rechts of naar onder (vanaf het 5de ook beide)
  - **figuren** (0.51): vlakke figuren benoemen bij een tekening, wie ben ik?, evenwijdig en loodrecht, ribben,
    zijvlakken en hoekpunten van ruimtefiguren, een grondplan met getallen en vanaf het 5de de ontvouwing van een
    kubus; sinds 0.52 (vanaf het 5de) hoe hoog elke kolom is, van voren gezien, en sinds 0.53 ook van rechts
- **Data, kans en logica** (0.51):
  - **tabellen en grafieken**: een staafdiagram, een lijndiagram en een tabel aflezen (hoeveel, waar het meest,
    hoeveel meer, samen) en in het 6de de mediaan; sinds 0.54 (4de tot 6de) zelf een staafdiagram kleuren op het
    rooster
  - **kans**: zeker, mogelijk of onmogelijk; wat heeft de grootste kans; vanaf het 5de de kans als breuk (3/5) en
    sinds 0.54 een kans-experiment: de computer trok 20 keer een knikker (turven), welke zak was het?
  - **sorteren en logica**: waar hoort een getal in een Venndiagram, welk getal hoort er niet bij, wie is de
    grootste?
- **Vraagstukken:**
  - verhaaltjes in **4 stappen**: lees (gegevens aanduiden, kiezen wat er gevraagd wordt), plan, reken in het
    **klad** (typ `0,75 x 3,20 = 2,40`; elke regel wordt nagekeken) en controleer (kan het kloppen?)
  - meteen antwoorden mag; fout = één tweede kans met een hulpje; tips met F1, nooit het antwoord (sinds 0.53 ook
    "Een tekening helpt hier" waar een tekening helpt)
  - een verhaalmachine mengt rekenstructuren met werelden (bakker, metselaar, boer …): duizenden verhalen,
    soms met een overbodig gegeven of een omgekeerde vraag
  - herkent denkfouten: een andere bewerking, gestopt na een tussenstap, niet omgezet, een overbodig gegeven …
  - **waar komt dit getal vandaan?** Elk getal in het klad komt uit het verhaal of uit een regel erboven; een
    juist antwoord via een verzonnen getal (`640 − 20 = 620`) wordt gemeld. Splitsen mag.
  - ook "wat overblijft na twee delen": 392 bloemkolen, 150 op woensdag en 131 op zaterdag, hoeveel de andere dagen?
  - **Speurneus**: zoek de fout in het klad van een ander kind, en zeg waarom
  - **schatten en controleren**: ongeveer hoeveel? Kan dat antwoord kloppen? Sinds 0.48 ook zonder verhaal: een kale
    bewerking schatten (298 × 7 is ongeveer 2 100) en "heb je genoeg geld?"; sinds 0.53 de grootteorde (hoeveel
    weegt een olifant: 50 kg, 500 kg of 5 000 kg?) en een aantal stippen schatten dat na 3 seconden verdwijnt
  - ook met tijd: hoe lang duurt de film, hoe laat komt de trein aan? Het klad kent kloktijden (`9.45 u + 35 min`)
  - **verhoudingen** (0.49, vanaf het 4de): een verhoudingstabel aanvullen, de regel van drie, recht of omgekeerd
    evenredig, gelijke verhoudingen (2 : 5 = 6 : ?) en verhoudingsgewijs vergelijken
  - sinds 0.51 ook ongelijk verdelen (vanaf het 5de), en in het 6de een mengsel, intrest, een prijs die met zoveel
    procent stijgt (`× 1,2` in één keer mag ook) en de ontbrekende dag bij een gemiddelde; sinds 0.52 in het 6de
    ook dichtheid (1 cm³ ijzer weegt 7,9 g: hoeveel weegt het blok?)
- **Snelrekenen** (Hoofdrekenen › Tafels, Optellen en aftrekken of Gemengd, met T of Z): 60 seconden zoveel mogelijk, of 20 sommen om het snelst, met een klok die
  meeloopt, records (+25 punten) en een overzicht van je laatste rondes. Zet de ouder de timer uit, dan is
  er alleen "20 sommen" zonder klok.
- **Taal › Zinsontleding** (de eerste stap van Taal, volgens het katholieke leerplan): een zin ontleden, stap voor
  stap zoals op school (pv, onderwerp, lijdend en meewerkend voorwerp; op Moeilijk ook het gezegde, de bwb en zinnen
  met twee persoonsvormen), of vrij kleuren met Tab. De zinnen komen van een zinnenmachine en uit een nagekeken lijst. Elk zinsdeel heeft een eigen kleur en zijn afkorting; F1 geeft de vraag van school en het
  proefje, daarna de leerstof. De andere delen van Taal (spelling …) staan al in het menu, in het
  grijs. Het plan: [docs/taal.md](docs/taal.md).
- **Taal › Werkwoordspelling** (0.26): een zin met een gat ("Gisteren ___ Noor in het park. (fietsen)"), stap voor
  stap zoals het denkschema van school (wie doet het, de stam, de regel, de vorm), of meteen typen met Tab.
  Tegenwoordige tijd (ik werk, hij wordt, word jij?), de verleden tijd van zwakke werkwoorden met 't kofschip en
  van sterke werkwoorden (de rijtjes: lopen – liep – gelopen), het voltooid deelwoord (gewerkt, gespeeld,
  gelopen), en een zin van de tegenwoordige naar de verleden tijd zetten.
  Sinds 0.55 ook **Alle tijden**: welke tijd is het (ott, ovt, vtt, vvt), zet een zin in een andere tijd, hebben of
  zijn, en de gebiedende wijs.
- **Taal › Woordsoorten** (0.55): **Woordsoorten aanduiden**: elk woord van een zin zijn woordsoort, met een kleur
  per woordsoort. Stap voor stap (zn, lidw, bn, ww, dan de rest) op Makkelijk en Normaal, of vrij kleuren met een
  cijfer (Tab; altijd op Moeilijk). Het programma ziet bn ↔ bijw, telw ↔ lidw (*een*) en vz ↔ bijw (*op*).
- **Taal › Spelling** (0.56): **Meervoud**, **Verkleinwoord** en **Open en gesloten lettergreep**, uit een
  woordenlijst met per woord de regel en het leerjaar. Het woord typen, de letters in het gat, kiezen welke
  schrijfwijze juist is (een trema kies je altijd), of de foutenjager (een fout woord in een zin aanwijzen en juist
  typen). Bij de lettergreep op Makkelijk en Normaal eerst splitsen: lange of korte klank? Een fout woord komt terug
  in Herhalen.
  Sinds 0.57 ook **d/t, b/p, ch/g aan het eind** (op Makkelijk en Normaal eerst het woord langer maken: hond → twee
  honden), **ei/ij, au/ou** (woordbeelden, met de familie van het woord) en **De doffe klank (-ig, -lijk)**, en
  **Gemengd**: 10 vragen uit Spelling door elkaar.
  Sinds 0.58 ook **Hoofdletters en leestekens** (de woorden aanduiden die een hoofdletter krijgen, het leesteken
  kiezen), **Trema, apostrof, koppelteken** (met het accent en de afkortingen; een trema of accent kies je altijd) en
  **Leenwoorden** (cadeau, chauffeur, logisch). Sinds 0.59 **Woordenschat:** Synoniemen en tegenstellingen (in een
  zin, de trappen van vergelijking, het overkoepelende woord) en Woorden maken (samenstellingen, afleidingen,
  tussenletters); sinds 0.60 ook Uitdrukkingen en spreekwoorden, Taal en mensen (formeel en informeel, communicatie,
  soorten taal, taalfamilie) en Gemengd. Sinds 0.61 in **Zinsontleding** ook Soorten zinnen (mededelend, vragend,
  uitroepend, gebiedend; enkelvoudig of samengesteld; niet of geen; een bevel maken), Zin bouwen (de stukken van een
  zin in volgorde zetten, één per rij, en de verplaatsproef) en Gemengd. Sinds 0.62 **Begrijpend lezen: Teksten lezen**
  (10 teksten voor het 5de in de 4 leesdoelen, 6 vragen per tekst en *Waar staat het?*: de zin aanduiden). Sinds 0.63
  eigen teksten voor het 4de en het 6de (tussentitels, twee schrijvers), vragen over verhalen en gedichten
  (personage, plaats en tijd, thema, verteller, rijm) en **Tekstsoorten** (21 korte stukjes: wat voor tekst, waarvoor,
  inhoudstafel, register, legende). Sinds 0.64 **Zinnen verbinden** (voegwoorden en signaalwoorden, één zin maken;
  in Zinsontleding) en **Tekst ordenen en verbeteren** (zinnen in volgorde, begin, midden of slot, het kernidee, wat
  kan er beter; in Begrijpend lezen). Sinds 0.65 **Alfabet en woordenboek** (alfabetisch ordenen, tussen welke
  trefwoorden, welk woord zoek je op; in Woordenschat) en de toekomende tijd (ottt) in Alle tijden.
- **Frans** (0.66, het derde vak in het hoofdmenu, voor het 5de en 6de): **Woordenschat** in 8 thema's (familie,
  thuis en dieren, de dag en het jaar, school, lichaam en kleren, eten, vrije tijd, weer en natuur; 377 woorden).
  Elk woord staat in een zin: lezen (*Wat betekent ‘chien’?*) en schrijven (*Hoe zeg je ‘de hond’ in het Frans?*),
  kiezen of typen (op Moeilijk sinds 0.99.14 ook: de Franse zin met een gat, *Mon ___ (neef) a douze ans.*).
  **Frans in het Frans** (0.99.9–0.99.14): Makkelijk in het Nederlands, op Normaal de opdrachten in het Frans, op
  Moeilijk ook de vragen, keuzes en de hulp; F4 (of de knop NL) toont het Nederlands. Een zelfstandig naamwoord
  schrijf je met le, la, l' of les, in de kleur van het lidwoord. Accenten
  typ je met e' (é), e` (è), c, (ç) … of klik je onder het antwoordvak; een vergeten accent of lidwoord is "Bijna!" en
  een tweede kans. Sinds 0.67 ook **De getallen tot 100** (zoals in België: septante, nonante) en **Wat hoort er
  niet bij?**, en het domein **Lidwoorden en naamwoorden**: le/la/un/une, du/de la/des (pas de, aimer le), au/du,
  petit/petite (en de plaats van het bijvoeglijk naamwoord) en vaste structuren (à vélo, au printemps, j'ai dix ans).
  Sinds 0.68 **Werkwoorden** in de tegenwoordige tijd: être en avoir (ook *zijn of hebben?*), -er stap voor stap
  (wie, stam, uitgang, je of j'), aller en faire, wie doet het? en vervoegen in een tabel. Sinds 0.69 ook **de nabije
  toekomst** (*demain, je vais jouer*), **de passé composé** (*hier, j'ai joué*, met être bij aller en arriver),
  **Welke tijd?** en **Omzetten** naar een andere tijd, stap voor stap (het eerste en het tweede woord). Sinds 0.70
  **Voornaamwoorden**: il/elle (ook voor dingen), moi/toi/lui, mon/ma/mes (sa maison = zijn én haar huis),
  ce/cet/cette/ces, quel/quelle en in het 6de le/la/les vóór het werkwoord. Sinds 0.71 **Zinnen en vragen**: zinnen
  maken (de stukken ordenen), ne … pas (ook pas de, en ne … plus/jamais), vragen stellen (vraagwoorden, est-ce que),
  antwoorden (ook een gesprekje in de frituur) en et/mais/parce que. Sinds 0.72 **Lezen en vertalen**: korte Franse
  teksten met vragen en "waar staat het?", vertalen naar het Nederlands en naar het Frans (kiezen, in het 6de ook
  typen) en woorden raden (ook valse vrienden). Sinds 0.76 **Cultuur** (weetjes over België en de Franstalige wereld),
  **Van buiten leren** (een tekstje dat stap voor stap woorden verliest, ook een eigen tekst van de ouder) en
  **Door elkaar** (heel Frans of alle woorden). Sinds 0.77 is heel Frans nagekeken en verbeterd. Sinds 0.99 is Frans compleet: genoeg
  kaartjes zodat een reeks niets herhaalt, en *s'il te plaît* (tegen jij) naast *s'il vous plaît* (tegen u). Sinds 0.99.1 wordt de
  handleiding vak per vak nagekeken en herschreven (de PDCA naar 1.0.0); de basis en Wiskunde (1) zijn af.
- **Schermen met vakken (schermen 1.0, 0.27–0.40; sinds 0.39 voor iedereen, ook Herhalen en Gemengd oefenen):** Cijferen en de gewone rekenvragen
  (Getallen, Hoofdrekenen, Breuken, Procenten, Meten, Tijd/geld/snelheid) schermen met vakken (zoals btop): de reeks
  bovenaan, de vraag op een band, het klad als kolom, het vak Tip ("Tip 1 van 3 ●○○") en de leerstof open waar er
  plaats is. Na een fout staan jouw klad en "Zo kan het" naast elkaar. **F3 = Rustig:** alleen de vraag en het klad.
  Een tekening (honderdveld, breukbalk, klok …), aanduiden op de getallenlijn, het digitale klokje, zelf kleuren, de
  wijzers, de schatkaart en Eenheden omzetten (ook de eenhedentabel) staan in het vak Vraag.
  **Vraagstukken oplossen:** het verhaal in Vraag (de vraagzin in het oranje), het vak Stappen onder het maatje, het
  klad naast of onder het verhaal; Tab = het klad, ↑↓ = een andere stap. **Speurneus** en **Schatten en
  controleren** op dezelfde manier (Speurneus met de stappen Welke regel? en Waarom fout?).
  **Zinsdelen:** de opdracht en de zin in Vraag (een lange zin breekt af), Stappen met wat je al vond, Tab = vrij
  kleuren (ook in de rand van Vraag). **Werkwoordspelling:** de zin, de keuzes en 't kofschip in Vraag ("Nu:" en
  "Toen:" bij Zet in de verleden tijd), Stappen met wat je al vond, Tab = meteen typen (dan zonder Stappen).
  Het plan: [werk/afgewerkt/schermen.md](werk/afgewerkt/schermen.md).
- **Niveaus volgens het leerjaar:**
  - Makkelijk = een jaar lager, Normaal = eigen leerjaar, Moeilijk = een jaar hoger, Heel moeilijk = twee jaar hoger.
  - Het leerjaar stelt de ouder in (Ouder/leraar › Kinderen). Volgend schooljaar schuift alles mee.
- **Herhalen en slim kiezen:**
  - na elke reeks (en na vrij oefenen): **fouten opnieuw** (dezelfde vragen) of **gelijkaardige vragen** (nieuwe getallen)
  - een **herhaalbak**: wat fout ging, komt de volgende dagen terug met nieuwe getallen (na 1, 3 en 7 dagen);
    na 3 keer juist is het beheerst
  - vragen die het kind de laatste 30 dagen al kreeg, komen niet opnieuw; wat vaak fout gaat, komt vaker
  - **▶ Verder** in het hoofdmenu: verder met de vorige oefening; was die af, dan stelt het eerst de herhaalvragen voor
  - **Gemengd oefenen** (Herhalen › Gemengd oefenen): 20 vragen door elkaar uit de thema's die je kiest, met het
    meeste gewicht voor wat lang niet geoefend werd ("fris houden"); het resultaat ook per thema. De ouder kan de
    thema's vastleggen (altijd, of één keer)
- **Punten en een avatar:**
  - punten voor elk juist antwoord (meer op een moeilijker niveau), bonussen voor 5 op rij, een reeks zonder fout
    en een onderwerp dat beheerst is; een vraag die al eens juist was, levert niets meer op
  - een **pixel-avatar** staat in het hoofdmenu en naast de oefeningen, en reageert:
    blij, trots, denken, oeps … met een kort tekstje ("Psst… Tel de kolommen!")
  - zonder kleuren of in ASCII-modus wordt het een tekstgezichtje zoals `[^_^]`
  - ouders zien het puntenlogboek (met de vraag bij elk punt) en kunnen bonuspunten geven
- **De winkel** (Mijn avatar → Winkel): een 30-tal items (vormen, kleuren, ogen, oren, haar, hoeden, accessoires)
  - eerst passen ("zo zie je eruit"), dan kopen met punten
  - bij elke aankoop een **rekenvraag**: *"Je hebt 200 punten, dit kost 70. Hoeveel heb je over?"*,
    vanaf het 5de leerjaar soms met korting (procenten); te weinig punten → *"hoeveel moet je nog sparen?"*
  - fout → *"Ben je zeker?"* en nog één kans; nog eens fout → een mini-lesje en een ludieke straf die de ouder kiest
    (standaard: *"de koerier is verdwaald, je pakje komt na 10 juiste antwoorden"*)
  - een **kast** om te wisselen wat je draagt, en combinaties om te bewaren
- **Een account per kind:** bij de start kies je wie er oefent ("Wie ben jij?"). Elk kind heeft eigen
  instellingen, en elk antwoord wordt bewaard (ook "vandaag al … vragen geoefend" blijft na een herstart).
- **Ouder/leraar** (achter een wachtwoord; via "Wie ben jij?" → Ouder/leraar, of `--ouder`):
  - **rapporten** per dag, week, maand, schooljaar of zelf gekozen periode: score, tijd, per dag, per vak › domein ›
    onderwerp (snelrekenen apart), meest gemaakte denkfouten en de laatste fouten met het juiste antwoord
  - een **kalender** met de dagen waarop geoefend werd
  - **antwoorden:** elke vraag met wat het kind antwoordde (ook de foute), met de details (denkfout, tijd, klad);
    met **H** steek je een vraag in de herhaalbak: het kind krijgt ze morgen terug, met nieuwe getallen
  - **export** naar CSV (Excel/LibreOffice, met vak en domein) en TXT, in de map Documenten/Leeravontuur
  - **kinderen beheren:** naam, leerjaar, weergave, timer zichtbaar of niet, pincode, Stoppen op slot, alle
    gegevens exporteren, alles wissen
  - **Stoppen op slot** (per kind, ook vooraf): het programma start meteen bij dat kind, en stoppen kan alleen met
    de **pin van ouder/leraar** (4 cijfers, bij "Wachtwoord en pin"); Ctrl-C doet dan niets. Openen: met de pin of
    `--ouder`
  - het deel ouder/leraar sluit vanzelf na 10 minuten zonder toets
- **Instellingen:** het kind kiest zelf de **schermkleuren** (Mijn avatar › Schermkleuren: ook voor
  **kleurenblindheid**, hoog contrast of zonder kleur). De ouder zet per kind de **weergave** (Ouder/leraar › Kinderen ›
  Weergave): eenvoudige tekens, muis, typrichting, avatar, animaties en het klokvenster.

## Installeren en starten

Je hebt **Python 3.10 of nieuwer** nodig.

### Linux (bv. Fedora)
Python staat er meestal al op.
```bash
git clone https://github.com/therif0/leeravontuur.git
cd leeravontuur
./leeravontuur-linux.sh
```
(of `python3 leeravontuur.py`). Een snelkoppeling in het startmenu maken (eenmalig):
`python3 leeravontuur.py --snelkoppeling`

### Windows
1. Installeer Python via [python.org](https://www.python.org/downloads/) of de Microsoft Store.
2. Open **Windows Terminal** (aanbevolen; het gewone opdrachtvenster werkt ook) en doe:
```bat
git clone https://github.com/therif0/leeravontuur.git
cd leeravontuur
py -m pip install -r requirements.txt
py leeravontuur.py
```
Daarna start je het ook met een **dubbelklik op leeravontuur-win.bat** in de map (zet er gerust een snelkoppeling
van op het bureaublad).
`requirements.txt` installeert op Windows één klein pakket (`windows-curses`). Op Linux installeert het niets.

Het venster moet minstens **80×24** tekens groot zijn; het best is **120×40**. Is het kleiner, dan toont het
programma bij het opstarten eerst het scherm **Venster**: hoe groot het venster nu is en wat elke grootte betekent.

De wijzerklok (bij **De klok**) verschijnt in een eigen venster met tkinter, dat bij Python hoort. Op Linux moet je
dat soms apart installeren: `sudo apt install python3-tk` (Ubuntu, Debian) of `sudo dnf install python3-tkinter`
(Fedora). Zonder tkinter tekent de terminal de klok zelf.

### Bijwerken
```bash
git pull
```
Tot versie 0.20.3 heette de starter `oefeningen.py`. Die naam werkt nog altijd (hij start `leeravontuur.py`).

## Handleiding
De volledige handleiding met schermafdrukken staat in [docs/handleiding](docs/handleiding/README.md): elk onderdeel,
elke optie, wat er per leerjaar aan bod komt, de herkende denkfouten, het deel ouder/leraar en alle startargumenten.

## Na een nieuwe versie
- Wat er nieuw is: [CHANGELOG.md](CHANGELOG.md).
- Een korte testlijst voor de ouder (± 15 minuten): [docs/testlijst.md](docs/testlijst.md).
- Iets leuk, moeilijk of kapot? In het hoofdmenu staat **Zeg het ons**; de ouder leest het in het deel ouder/leraar bij
  **Opmerkingen** (het bestand `feedback.txt` in de gegevensmap). Er wordt niets verstuurd.

## Opties bij het starten
| Argument | Wat het doet |
|---|---|
| `--kleurenblind` | kleuren voor rood-groen-kleurenblindheid (blauw = juist, oranje = fout); `--kleurenblind blauw-geel` voor blauw-geel |
| `--contrast` | hoog contrast (zwart-wit) |
| `--geen-kleur` | geen kleuren |
| `--ascii` | alleen eenvoudige tekens (voor oude terminals) |
| `--ouder` | meteen naar het deel ouder/leraar (ook om Stoppen op slot te openen) |
| `--geen-muis` | muis uit, zodat je tekst gewoon kunt selecteren (met de muis aan lukt dat meestal met Shift ingedrukt) |
| `--versie` | versie tonen |
| `--fouten` | de laatste onverwachte fouten tonen (uit `fouten.log`, om door te sturen als er iets misloopt) |
| `--test` | de automatische tests uitvoeren |

De kleuren kan het kind ook kiezen in Mijn avatar › Schermkleuren, de rest zet de ouder per kind in Ouder/leraar ›
Kinderen › Weergave; dat wordt bewaard. Een startargument geldt alleen zolang het programma loopt.

## Wachtwoord van ouder/leraar vergeten?
```bash
python3 leeravontuur.py --wachtwoord-vergeten
```
Het programma toont een vraagcode (`HV-…`): stuur die naar Solve It Now en plak de ontgrendelcode (`HO1-…`) die je
terugkrijgt. Dat wist alleen het wachtwoord; de gegevens van de kinderen blijven bewaard. Zo kan een kind het
wachtwoord niet zelf wissen. Het wachtwoord is een slot tegen nieuwsgierige kinderen, geen echte beveiliging: wie de
bestanden op de computer kan aanpassen, kan het omzeilen. Wil je het echt
afschermen, geef je kind dan een eigen gebruikersaccount op de computer.

## Waar staan de gegevens?
| Systeem | Map |
|---|---|
| Windows | `%APPDATA%\Leeravontuur` |
| Linux | `~/.local/share/leeravontuur` |

Daar staat het bestand `leeravontuur.db` met de kinderen, hun instellingen en elk antwoord (met datum en
antwoordtijd). Er worden geen gegevens verstuurd: alles blijft op de computer.

**Reservekopieën en fouten:**
- In de submap `reserve` staat elke dag een kopie (de laatste 7 dagen; ververst bij het afsluiten), en een kopie
  van vóór elke grote update van het programma.
- Raakt `leeravontuur.db` toch beschadigd, dan zet het programma zelf de nieuwste goede kopie terug (en zegt het
  dat). Het beschadigde bestand blijft staan als `leeravontuur.db.beschadigd-…`.
- Zelf een kopie terugzetten: sluit het programma en kopieer een bestand uit `reserve` naar `leeravontuur.db`.
- Loopt er iets onverwachts mis, dan komt het kind terug in het menu en wordt de fout bewaard in `fouten.log`
  (bekijk met `--fouten`). Het programma twee keer tegelijk openen geeft eerst een waarschuwing.

## Voor ontwikkelaars
- Structuur en afspraken: [CLAUDE.md](CLAUDE.md). Het volledige plan: [docs/plan.md](docs/plan.md).
- Tests: `python3 -m unittest discover -s tests`. Ze draaien ook automatisch op Windows en Linux (GitHub Actions).

## Licentie
Alle rechten voorbehouden ([LICENSE](LICENSE)): gebruiken, kopiëren, verspreiden of aanpassen mag alleen met een
schriftelijke licentie van Solve It Now. Versies tot en met 0.28.0 stonden onder CC BY-NC-SA 4.0.
