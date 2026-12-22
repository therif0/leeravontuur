# De kaartjesmaker: meer verschillende vragen zonder elk kaartje apart te schrijven

**Status:** afgewerkt: K1 tot K5 gebouwd in 1.2.1–1.2.5 (22/12/2026, PR #236 en #237 voor K4 en K5). Loste #158 op en legt de basis voor de
regelonderwerpen van Frans (#226).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** alles is samengevoegd in `main`. K5 (1.2.5): de thesaurus (80 woorden, 160 vragen), 10 groepen, 29
  Uitdrukkingen, 26 Woorden maken en 13 Hoofdletters. Heel Taal haalt 60 per leerjaar; één regel in de test bewaakt het.
- **De 32 aangepaste vragen** van K4 en K5 zijn in de chat nagekeken (22/12): geen fouten, ub106 en ub110 nog wat bijgeschaafd.
  1.2.4 en 1.2.5 zijn na zijn akkoord samengevoegd. Frans (#226) krijgt in januari een eigen werkbestand.
- **Afspraak over de lezers** (de ontwikkelaar, 22/12): antwoordt maar één AI anders, dan telt dat niet mee, tenzij de opmerking een
  echte fout aanwijst.
- **K4 is gebouwd** (1.2.4, branch `versie-1.2.4`, gestapeld op 1.2.3): 30 rijen Zinnen verbinden, 30 Taal en mensen, 31 Tekst ordenen,
  15 Leenwoorden en 17 stukjes (51 vragen) Tekstsoorten. Elk van de zes onderwerpen haalt 60 per leerjaar (een test bewaakt het).
- **Afwijking van het plan:** 17 stukjes in plaats van 10. Leerjaar 6 krijgt alleen de stukjes van 5 en 6 en stond op 41;
  daarom 7 stukjes op het niveau van leerjaar 5.
- **Omdat en dus** zijn in leerjaar 3 nu ook juist (7 en 6 zinnen), het voorstel uit K2.
- **De zes lezers van K4** (22/12): 157 vragen, 3 andere antwoorden op 942 (telkens één lezer: vergissingen). Zes vragen zijn
  duidelijker gemaakt: zv134, to132, to133, to144, *lawine* en ts_toren. *Of* bleek nog eens te kunnen waar het fout stond.
- **De zes lezers van K5** (22/12): 225 vragen, 5 andere antwoorden op 1350. Een *speelgoedauto* is ook een soort speelgoed: die
  vraag is vervangen. Ook 11 woorden van de thesaurus, *tomatensoep*, ub106 en ub110 klinken nu natuurlijker of zijn vervangen.
  Neem dit mee: het synoniem en de tegenstelling moeten letterlijk in de zin passen (*Het is vol volk in de winkel* wringt).
- **K3 is klaar** (1.2.3, branch `versie-1.2.3`, gestapeld op 1.2.2): 18 rijen Tekst ordenen, 10 Leenwoorden, 4 stukjes (12 vragen)
  Tekstsoorten en 8 Uitdrukkingen. Die laatste stond niet in het plan: de meting gaf 24 in leerjaar 3. K1 en K2 zijn nagekeken.
- **De zes lezers van K3** (22/12): 90 vragen (48 nieuwe, 42 oudere), 1 ander antwoord op 540 (een vergissing). Aangepast: een zin
  voor *het midden* verwijst nu naar iets dat al gebeurde (*weer, ook nog, die*), en de vraag is *Waar past deze zin het best?*;
  *uit je vel springen* is *heel boos worden*. Ook to04, to107, ub01 en ub12 zijn duidelijker.
- **De zes lezers van K2** (22/12): 62 vragen (33 nieuwe, 29 oudere van leerjaar 3), 1 ander antwoord op 372 (een vergissing).
  Bij 5 vragen was een foute keuze toch te verdedigen; die keuze of de vraag is vervangen: zv01, zv08, zv101, zv102, ts05.
  Neem dit mee in K3: *of* en *want* kunnen vaker dan je denkt; een keuze die op de woordvolgorde strandt, is veiliger.
- **Evenwicht** (de ontwikkelaar, 22/12): *en* was 6 keer juist en maar 1 keer een foute keuze. Nu is elk juist voegwoord van
  leerjaar 3 ook minstens 5 keer een foute keuze (een test bewaakt het). *Omdat* en *dus* zijn er alleen een foute keuze:
  in K4 ook zinnen waar ze juist zijn (voorstel).
- **De zes lezers van K1** (22/12): 135 zinnen, 9 andere antwoorden (telkens één lezer tegen vijf: vergissingen). Gekozen door
  de ontwikkelaar: een bevel met een ! (*Zet je helm op!*) heeft twee juiste antwoorden (veld `ook`), met evenveel punten
  en de zin dat het andere ook juist was. Daarnaast staat er bij elk tafereel een rustig bevel met een punt. *Met haar
  hond* werd *met de hond*. Neem dit mee in K2: kan een zin twee antwoorden hebben, geef ze dan allebei.
- **Bewijs:** `tests/test_genoeg_vragen.py` (K2), `tests/test_kaartjesmaker.py`, `tests/test_t7_zinsontleding.py`, de volledige suite, tmux 80×24.
- **Valkuilen:** een id van een sjabloon of tafereel nooit hernoemen; een geschrapte zin mag Herhalen niet breken.

## Gekozen (de ontwikkelaar, 22/12/2026)
1. **De aanpak mag zo:** regels met sjablonen, betekenis met de matrix. Claude schrijft de rijen zelf; de ontwikkelaar
   hoeft daar geen prompt voor te draaien.
2. **30 + 30:** eerst minstens 30 verschillende vragen per leerjaar, grondig nagekeken. Daarna nog eens 30 erbij.
3. **Drie onafhankelijke lezers:** de ontwikkelaar geeft de vragen (zonder antwoord) met de prompt hieronder aan GPT,
   Copilot en/of Claude, en plakt hun antwoorden in de chat. Zij nemen de plaats in van een reviewer-agent. Daarna leest
   de ontwikkelaar zelf 20 vragen per fase.
4. **Herhalen: dezelfde zin**, zoals nu. Een test bewaakt dat elke nieuwe vraag na een fout ook echt terugkomt.

## De thesaurus (K5)
De ontwikkelaar (22/12/2026): een thesaurus, dan zijn er ook tegenstellingen; zelf gemaakt, met een leerjaar per woord, 80 woorden.
- **Waarom een eigen lijst.** Open Dutch WordNet is gratis en telt ongeveer 54 000 woorden, maar maar 342 verbanden tussen
  tegenstellingen. Van 15 gewone woorden hadden er 4 een bruikbaar synoniem en 1 een tegenstelling. De licentie (CC BY-SA 4.0)
  vraagt bovendien om een aangepaste lijst onder dezelfde licentie te delen.
- **Een regel = één betekenis** in `inhoud/taal/woordenschat/thesaurus.json`: `id, leerjaar, woord, zin, zelfde, omgekeerd, ander`.
  *Oud* bij opa (*jong*) en *oud* bij een fiets (*nieuw*) zijn twee regels.
- **Twee vragen per regel.** Het juiste antwoord van de ene is de denkfout van de andere; `ander` is geen van beide.
- **Evenwicht.** De thesaurus weegt samen evenveel als de geschreven synoniemen en tegenstellingen, hoeveel woorden er ook
  bijkomen. Zo blijven de trappen, het overkoepelende woord en de nuance aan bod komen.
- **Valkuil:** een woord dat op de spiekbrief of in een tip staat, mag geen antwoord zijn (een test bewaakt het).

## Waarom
Een kind van het 3de leerjaar ziet in sommige onderwerpen van Taal na 1 of 2 reeksen van 10 dezelfde vragen terug.
Gemeten op 1.2.0 (verschillende vragen per leerjaar, 1500 keer `maak`):

| Onderwerp | L3 | L4 | L5 | L6 |
|---|---|---|---|---|
| Leenwoorden | **12** | 187 | 275 | 348 |
| Zinnen verbinden | **12** | 23 | 44 | 56 |
| Tekst ordenen en verbeteren | **12** | 31 | 34 | 45 |
| Taal en mensen | **17** | 39 | 67 | 82 |
| Soorten zinnen | **20** | 38 | 64 | 80 |
| Tekstsoorten | **20** | **20** | 44 | 41 |

De ontwikkelaar (22/12): kan een motor kaartjes maken, zoals bij de vraagstukken? En: Claude kan er vooraf een paar
honderd maken in een vaste vorm (een matrix), die daarna nagekeken worden.

## Het idee: twee manieren, één lijst
**De scheidingslijn:** geeft een *regel* het antwoord, dan maakt het programma de vragen. Beslist de *betekenis*, dan
schrijft Claude ze vooraf in een matrix.

| | A. Regel → sjabloon | B. Betekenis → matrix |
|---|---|---|
| Wie maakt de vraag | het programma, uit een sjabloon en een tafereel | Claude, vooraf, één rij per vraag |
| Nakijken | elke zin wordt uitgeschreven; tests kijken de regels na, de drie lezers de zinnen | tests kijken de vorm na, de drie lezers elke rij |
| Voor | Soorten zinnen; later Frans (du / de la / des, au / à la, moi / toi) | Zinnen verbinden, Taal en mensen, Tekst ordenen, Leenwoorden, Tekstsoorten |

Voor het kind verandert er niets aan het scherm: het zijn dezelfde kaartjes, met dezelfde tips en tweede kans.
Er komt nooit een AI in het programma zelf: alles staat vooraf in de lijst en is nagekeken.

### A. Sjablonen met taferelen (Soorten zinnen)
De zinnenmachine van Zinsontleding is hier niet goed genoeg: ze combineert vrij. Dat gaf in een steekproef *In het park
brengen de leerlingen een rode appel* en *De meester toonde de tekening terwijl oma het koekje bakte*. Voor ontleden
stoort dat minder, maar het klinkt vreemd. Daarom **taferelen**: woorden die samen kloppen, zoals de werelden van de
vraagstukken.

Eén tafereel: *onze buurvrouw · geeft · de planten water · elke avond · in de tuin*. Daaruit komen:

| Sjabloon | Zin | Antwoord |
|---|---|---|
| gewoon | Onze buurvrouw geeft de planten water. | mededelend |
| tijd vooraan | Elke avond geeft onze buurvrouw de planten water. | mededelend |
| ja/nee-vraag | Geeft onze buurvrouw de planten water? | vragend |
| wie | Wie geeft de planten water? | vragend |
| waar / wanneer | Wanneer geeft onze buurvrouw de planten water? | vragend |
| ik weet niet | Ik weet niet wie de planten water geeft. | mededelend (de valstrik) |
| wat een … | Wat een mooie planten! | uitroepend |
| tussenwerpsel | Oei, de planten zijn helemaal droog! | uitroepend |

- De uitroepen staan volledig in het tafereel: een regel kan ze niet maken.
- 15 taferelen × 8 sjablonen = ongeveer 120 zinnen. Maar het blijven **8 patronen**: dat getal telt mee.
- Eerst wordt het patroon gekozen, dan het tafereel. Zo krijgt het kind geen vijf ja/nee-vragen na elkaar.
- De gebiedende zin komt vanaf het 4de leerjaar, zoals nu: elk tafereel heeft daarvoor ook een bevel (*Geef de planten
  wat water.*), dus 15 × 9 = 135 zinnen.

### B. De matrix
Eén rij = één vraag. Vaste kolommen, zodat een test elke rij kan nakijken: `id` · `soort` · `leerjaar` · de vraag ·
`juist` · `fout` (met de denkfout) · `uitleg`. Dat is de vorm die de lijsten nu al hebben.

De matrix zegt vooraf **hoeveel rijen er in elk vakje komen**, zodat er geen gaten of klonters zijn. Bijvoorbeeld
Zinnen verbinden, 3de leerjaar (nu → doel):

| Voegwoord | en | maar | want | of | toen |
|---|---|---|---|---|---|
| Rijen | 2 → 6 | 4 → 6 | 2 → 6 | 2 → 6 | 2 → 6 |

Voorbeelden van rijen:

| Onderwerp | Vraag | Juist | Fout |
|---|---|---|---|
| Zinnen verbinden | We blijven binnen, ___ het onweert. | want | maar · of |
| Zinnen verbinden | Mila is moe, ___ ze wil nog niet slapen. | maar | want · of |
| Zinnen verbinden | De bel ging ___ we nog aan het spelen waren. | toen | want · of |
| Taal en mensen | Je schrijft een e-mail aan de directeur van het zwembad. Hoe begin je? | Geachte directeur, | Hé daar! · Dag schat, |
| Taal en mensen | De trainer stuurt een berichtje naar de ouders. Wie is de ontvanger? | de ouders | de trainer · het berichtje |
| Tekst ordenen | Tot slot kreeg iedereen een stuk taart. Waar hoort deze zin? | het slot | het begin · het midden |
| Leenwoorden | r_dio (a of aa?) | radio | raadio |

**Wat vaak misgaat:** twee antwoorden die allebei kunnen. *Tom is klein, ___ hij is snel*: maar past, en *en* ook. Vaste
regel: *en* is nooit een foute keuze waar het ook kan. De lezers vullen elke foute keuze in en melden wat ook kan.

## Hoeveel
Een vraag van L3 komt ook in L4 en hoger voor. Daarom volstaat het om vooral L3 aan te vullen.

| Onderwerp | Manier | Ronde 1: minstens 30 | Ronde 2: minstens 60 |
|---|---|---|---|
| Soorten zinnen | A | ± 120 zinnen | al gehaald |
| Zinnen verbinden | B | 18 rijen | 30 rijen |
| Taal en mensen | B | 15 rijen | 30 rijen |
| Tekst ordenen | B | 18 rijen (8 verhaaltjes, 10 × begin, midden of slot) | 30 rijen |
| Leenwoorden | B | 9 woorden (elk woord geeft 2 vragen), bv. radio, lama, agenda, kano | 15 woorden |
| Tekstsoorten | B | 4 stukjes met elk 3 vragen | 17 stukjes met elk 3 vragen |

Samen ongeveer 70 rijen in ronde 1 en 135 in ronde 2, naast de zinnen uit de sjablonen.

## Het nakijken door drie lezers
1. Claude maakt per fase een CSV: `id;onderwerp;leerjaar;vraag;a;b;c;d` (d kan leeg zijn). De keuzes staan door elkaar en **het juiste
   antwoord staat er niet in**. Claude houdt de sleutel apart.
2. De ontwikkelaar geeft de CSV met deze prompt aan elke lezer, telkens in een nieuw gesprek:

```
Je bent een ervaren leerkracht lager onderwijs in Vlaanderen. In het CSV-bestand staan meerkeuzevragen Nederlands voor
kinderen. De kolommen: id;onderwerp;leerjaar;vraag;a;b;c;d (d kan leeg zijn). Het juiste antwoord
staat er niet bij.

Los elke vraag zelf op. Vul daarna ook elke andere keuze in en ga na of die ook verdedigbaar is.
Gebruik Standaardnederlands zoals in België. Vlaamse woorden die in Van Dale staan, zijn goed.

Geef voor elke vraag precies één regel, in een codeblok, zonder kop en zonder extra tekst:
id;antwoord;ook_mogelijk;probleem;opmerking
- antwoord: a, b, c of d (de beste keuze)
- ook_mogelijk: de letters van andere keuzes die ook juist kunnen zijn, of -
- probleem: geen, dubbel, taalfout, onnatuurlijk, te_moeilijk of onduidelijk
- opmerking: hoogstens 12 woorden, of - (gebruik geen puntkomma)

Sla geen enkele vraag over. Twijfel je, zeg dat dan: gok niet.
```

3. De ontwikkelaar plakt de drie antwoorden in de chat. Claude vergelijkt ze met de sleutel: elke rij waar een lezer iets
   anders antwoordt, een tweede keuze ziet of een probleem meldt, wordt bekeken en zo nodig herschreven of geschrapt.
4. Een herschreven rij gaat opnieuw langs minstens één lezer. Pas daarna wordt de fase samengevoegd.

## Hoe het in de code past
- `kern/kaartjes.py` blijft de basis. `Kaartjes.alle()` geeft de geschreven kaartjes én de uitgeschreven sjablonen.
- Nieuw: `kern/kaartjesmaker.py` (sjabloon × tafereel → kaartjes) en `inhoud/taal/zinsontleding/taferelen.json`.
- Alles wordt vooraf uitgeschreven, niet per vraag verzonnen. De lijst is dus eindig: een test overloopt **elke** zin.
- Vaste ids (`sz/<sjabloon>.<tafereel>`), nooit hernoemen: de herhaalbak onthoudt ze. Bestaande ids blijven. Geen
  migratie, geen wijziging aan het menu.

## Bewaking (tests)
- Elk onderwerp van Taal: minstens 60 verschillende vragen per leerjaar (30 na ronde 1), en bij
  sjablonen minstens 6 patronen. Een onderwerp dat bewust een kleine lijst heeft, staat met de reden in de test.
- Elke rij: alle velden, geen dubbele id of vraag, het juiste antwoord niet bij de foute, past in 80×24.
- Herhalen: elke nieuwe vraag kan in de herhaalbak en komt terug als dezelfde zin.
- Elke uitgeschreven zin: een hoofdletter, het juiste leesteken, en het antwoord dat bij het sjabloon hoort.

## Fasen
| Fase | Versie | Wat |
|---|---|---|
| K1 | 1.2.1 | De kaartjesmaker met taferelen, Soorten zinnen, de tests |
| K2 | 1.2.2 | De matrix voor Zinnen verbinden en Taal en mensen |
| K3 | 1.2.3 | De matrix voor Tekst ordenen, Leenwoorden en Tekstsoorten; de test op 30 voor heel Taal; #158 dicht |
| K4 | 1.2.4 | Ronde 2: nog eens 30 erbij, op dezelfde manier nagekeken |
| K5 | 1.2.5 | De thesaurus voor Synoniemen, en Uitdrukkingen, Woorden maken en Hoofdletters; 60 voor heel Taal |
| later | januari | Frans (#226): de regelonderwerpen met A, de rest met B; een eigen werkbestand |

Per fase: een pull request, de CSV voor de drie lezers, en samenvoegen pas als hun opmerkingen verwerkt zijn.

## Niet nu
- Het leesteken verraadt nu het antwoord bij Soorten zinnen (? = vragend). Een moeilijkere vorm zonder leesteken is een
  idee voor later.
- De vreemde combinaties in de zinnenmachine zelf (Zinsontleding, Woordsoorten): de taferelen kunnen daar later ook helpen.
- **Motiveren bij een tweede fout** (de ontwikkelaar, 22/12): bij Herhalen bijhouden dat het kind deze oefening al
  maakte, en als het opnieuw fout is, een manier vinden om het toch te motiveren.
