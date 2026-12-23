# Leesteksten waar je iets van leert

**Status:** afgewerkt (1.13.0, 23/12/2026): L1 in 1.3.1, L2 en L5 (5de) in 1.5.0, L6 in 1.10.0, L3 (6de) in 1.12.0, L4 (4de) in 1.13.0. Alles is gebouwd. Alle aanbevelingen hieronder zijn goedgekeurd.
**Vak › domein:** Taal › Begrijpend lezen › Teksten lezen. Zie ook [begrijpend-lezen](begrijpend-lezen.md).

## Waarom
- Het testkind las alle teksten in enkele sessies, en daarna kwamen ze terug.
- Het vond de onderwerpen saai en wil **iets nieuws leren**: brandweer, Egypte, geschiedenis, technologie.

## Gemeten (22/12)
| | 4de | 5de | 6de |
|---|---|---|---|
| Teksten nu | 10 | 10 | 10 |
| Waarvan informatief (doel *informeren*) | 3 | 3 | 3 |

Een reeks is één tekst, dus na 10 keer is alles gelezen. De test op genoeg vragen telt de vragen (60 per leerjaar) en
zag dat niet. Van de 30 teksten zijn er 21 een verhaal, reclame, brief, recept of spelregel.

## Voorstel
1. **20 nieuwe weetteksten per leerjaar** (4de, 5de, 6de): van 10 naar 30 teksten, 60 nieuwe in totaal. Het 5de eerst.
2. **Zelf kiezen:** bij *Een tekst* toont het programma 3 titels die het kind nog niet las, elk met het thema. Kiezen mag met een
   toets of klik; de onderste keuze is *Verras mij*.
3. **Na de vragen: "Wist je dat?"** met één extra weetje dat niet in de tekst stond.
4. **Alles gelezen?** Dan eerst de tekst van het langst geleden, met "Deze tekst las je al." Nu is het toeval.
5. **Een test telt voortaan teksten**, niet alleen vragen: minstens 30 per leerjaar.

De verhalen, brieven en reclames blijven: ze oefenen andere doelen van het leerplan (personage, betrouwbaarheid, doel).

## Thema's en titels (voorstel voor het 5de)
| Thema | Teksten |
|---|---|
| Helpers in nood | Brandweer: wat doet elke seconde? · De noodcentrale 112 · Een speurhond aan het werk |
| Oude volken | Mummies · Hoe bouw je een piramide? · Een dag bij de Romeinen · De Vikingen en hun schepen |
| Geschiedenis | Een ridder in zijn harnas · Pest in de stad · De eerste boekdrukkers · Kinderen in de mijn |
| Techniek | Hoe werkt een robotstofzuiger? · Wat gebeurt er als je een bericht stuurt? · Windmolens op zee · De eerste fiets |
| Ruimte en aarde | Leven in het ruimtestation ISS · Waarom beeft de aarde? · Vulkanen |
| Dieren en lichaam | De octopus · Waarom slaap je? |

## Voorbeeld (5de, om te laten lezen)
**Mummies**

> In het oude Egypte geloofden de mensen in een leven na de dood. De ziel had dan nog altijd een lichaam nodig, dachten ze.
> Daarom mocht het lichaam niet vergaan. Ze maakten er een mummie van.
>
> Dat was een vreemd werk. Met een lange haak haalden ze de hersenen weg, door de neus! Ook de maag, de lever, de longen en de
> darmen gingen eruit. Die kregen vaak elk een eigen pot. Het hart bleef meestal zitten.
>
> Daarna moest het lichaam drogen. Ze bedekten het met natron, een soort zout. Dat zoog al het vocht op. Na ongeveer veertig
> dagen was het lichaam droog. Dan wikkelden ze het in lange repen linnen. Alles samen duurde het zowat zeventig dagen.
>
> Niet alleen mensen werden een mummie. In Egypte vond men ook heel veel mummies van katten. Veel daarvan waren een geschenk
> voor Bastet, een godin die op een kat leek.

| Soort | Vraag | Juist | Fout |
|---|---|---|---|
| oorzaak | Waarom maakten de Egyptenaren mummies? | De ziel had het lichaam nog nodig. | Ze wilden het hart bewaren. · Ze wilden de goden bang maken. · Er was geen plaats om iemand te begraven. |
| letterlijk | Wat bleef meestal in het lichaam? | het hart | de hersenen · de longen · de maag |
| woord | Wat deed de natron? | het vocht opzuigen | het lichaam inwikkelen · de potten sluiten · de hersenen losmaken |
| verwijs | "**Die** kregen vaak elk een eigen pot." Wat is *die*? | de maag, de lever, de longen en de darmen | de hersenen · de mummies · de haken |
| volgorde | Wat gebeurde het laatst? | het lichaam inwikkelen | drogen in natron · de hersenen weghalen · de maag eruit halen |
| conclusie | Waarom liet men het lichaam zo lang drogen? | Een droog lichaam vergaat niet zo snel. | Dan werd het lichter om te dragen. · Dan paste het in een pot. · Zo had men tijd om te feesten. |

**Wist je dat?** Rond 1890 ging een schip met tot 180.000 kattenmummies naar Engeland. Daar werd er mest van gemaakt.

Bronnen: Australian Museum, Sydney University Museum, Smithsonian, Natural History Museum en het Manchester Museum.

## De feiten moeten kloppen
- Elk feit komt uit minstens één museum, encyclopedie of officiële bron. De bron staat bij de tekst in het JSON-bestand (`bron_feiten`),
  niet op het scherm.
- **Verhalen uit de heilige boeken** (gevraagd door de ontwikkelaar, 22/12; gebouwd in 1.4.1): twee uit de Koran, twee uit het Nieuwe
  Testament, twee uit de Thora. Afspraken: het boek staat in de eerste zin en bij het thema; navertellen, niets verzinnen (hoofdstuk en
  vers in `bron_feiten`); elke godsdienst evenveel verhalen en dezelfde toon; nooit een vraag over wat waar is of wat je gelooft.
- Daarna de rondes met andere AI's zoals bij de zinnen van Taal: klopt het feit, is er één juist antwoord, past het bij het leerjaar?
- Oorlog, dood en ziekte: eerlijk maar zacht, zonder akelige details voor het 4de.

## Keuzes voor de ontwikkelaar (aanbeveling tussen haakjes)
1. Hoeveel nieuwe teksten per leerjaar: 10, 20 of 30? (20)
2. Kiest het kind zelf uit 3 titels? (ja, met *Verras mij*)
3. "Wist je dat?" na de vragen? (ja)
4. Welke thema's van de tabel moeten erbij of weg? (laat het testkind er 5 aanduiden: die komen eerst)
5. Mag de tekst langer zijn dan nu (120–190 woorden)? (nee, even lang: het blijft een oefening van ± 10 minuten)

## Ideeën van de ontwikkelaar (22/12, tijdens L1): "actie" op 22/12 (`werk/zelfstandig.md`)
**A. Andere vragen bij dezelfde tekst.** Leest het kind een tekst opnieuw, dan krijgt het een tweede reeks vragen.
- Elke tekst krijgt een reeks A en een reeks B van 5 à 6 vragen. Bij de eerste keer A, bij de tweede keer B, daarna om beurten.
- Reeks B vraagt meer denkwerk (conclusie, woordbetekenis, mening), want het kind kent de tekst al.
- Bij de keuze staat dan "las je al · nieuwe vragen". Bewaarde antwoorden blijven gelden: er komen alleen nieuwe vraag-ids bij.

**B. Een lange tekst op meer pagina's.** Het kind moet echt zoeken, zoals in een boek. **Gekozen door de ontwikkelaar (22/12): bladeren per
pagina, niet scrollen.** Bladeren is gebouwd in 1.4.2 voor alle teksten, de zes lange teksten in 1.10.0.
- Een pagina is een afgerond stuk van het verhaal en past volledig in het tekstvak boven de vraag. Op 80×24 zijn dat 7 regels, dus ongeveer 75
  woorden. Een lange tekst telt dan 5 à 6 pagina's (± 400 woorden). Een zin loopt nooit door op de volgende pagina.
- Bladeren met PgUp en PgDn, het wieltje of een klik; in de rand staat "pagina 2 van 6". De pagina's zijn op elk scherm dezelfde.
- De vragen gaan door elkaar over alle pagina's. Bij een vraag springt het programma niet zelf naar de juiste pagina; dat doet pas tip 2.
- Het hoeft niet in één keer: stoppen en later verdergaan kan al sinds 1.3.0, en de tekst blijft dan op dezelfde pagina staan.
- Voor het 5de en het 6de, bij de keuze te herkennen aan "lang, 6 pagina's". Dit past keuze 5 hierboven aan: gewone teksten blijven even
  lang, de lange komen erbij.

| Vraag | Aanbeveling |
|---|---|
| 6. Reeks B bij alle teksten of alleen bij de weetteksten? | alle teksten, de 20 van het 5de eerst |
| 7. Hoeveel lange teksten per leerjaar? | 3 om te beginnen, dan kijken hoe het testkind ze vindt |
| 9. Ook de gewone teksten per pagina in plaats van scrollen? | **ja (22/12), gebouwd in 1.4.2** |
| 8. Wat eerst? | A vóór B: A geeft het snelst dubbel zoveel leeswerk zonder nieuw scherm |

## Titels voor het 6de (L3, 1.12; keuze van Claude, 23/12)
| Thema | Teksten |
|---|---|
| Geschiedenis | De Berlijnse Muur · Kerstmis in de loopgraven · Vrouwen mogen stemmen · De Zijderoute |
| Uitvinders en onderzoekers | Marie Curie · De schimmel die levens redt · Ada en de eerste computer · Mercator tekent de wereld |
| Techniek | Hoe weet je gsm waar je bent? · Hoe leert een computer? · De zwarte doos is oranje · Een sterk wachtwoord |
| Ruimte en aarde | Zwarte gaten · Waarom is er eb en vloed? · Het noorderlicht |
| Dieren en lichaam | Trekvogels · Je hart, een pomp die nooit rust · Hoe werkt een vaccin? |
| Samenleving | Waar komt je T-shirt vandaan? · De eerste Olympische Spelen |

Elke tekst: 150 à 190 woorden, reeks A van 6 à 7 vragen en reeks B van 5, een weetje en minstens 2 bronnen. De 10 oudere teksten van het 6de krijgen ook een reeks B.

## Fasen (pas na "actie")
- **L1** (gebouwd, 1.3.1): zelf kiezen, "Wist je dat?", de volgorde als alles gelezen is, de test; de eerste 10 teksten voor het 5de.
- **L2** (gebouwd, 1.5.0): nog 10 voor het 5de.
- **L3** (gebouwd, 1.12.0): 20 voor het 6de, met reeks B voor alle teksten van het 6de.
- **L4** (gebouwd, 1.13.0): 20 voor het 4de, met reeks B voor alle teksten van het 4de.
- **L5** (gebouwd voor het 5de, 1.5.0): andere vragen bij dezelfde tekst; het 6de en het 4de samen met L3 en L4 (gebouwd). **L6** (gebouwd, 1.10.0): 3 lange teksten van 6 pagina's voor het 5de en 3 voor het 6de.
