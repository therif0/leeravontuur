# De kaartjesmaker: meer verschillende vragen zonder elk kaartje apart te schrijven

**Status:** in overleg (22/12/2026). Lost #158 op en legt de basis voor de regelonderwerpen van Frans (#226).
Nog niet bouwen: eerst de open vragen onderaan, dan "actie".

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
| Nakijken | elke zin wordt uitgeschreven; tests kijken de regels na, een lezer de taferelen | tests kijken de vorm na, een tweede lezer elke rij |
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
- De gebiedende zin komt pas vanaf het 5de leerjaar, zoals nu.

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
regel: *en* is nooit een foute keuze waar het ook kan. De tweede lezer vult elke foute keuze in en leest de zin.

## Hoeveel (voorstel)
Minstens **30 verschillende vragen** in elk leerjaar: 3 reeksen van 10 zonder herhaling.

| Onderwerp | Erbij | Manier |
|---|---|---|
| Soorten zinnen | ± 120 zinnen (L3 en hoger) | A |
| Zinnen verbinden | 18 voor L3, 10 voor L4 | B |
| Taal en mensen | 15 voor L3 | B |
| Tekst ordenen | 18 voor L3 (8 verhaaltjes, 10 × begin, midden of slot) | B |
| Leenwoorden | 9 woorden voor L3 (elk woord geeft 2 vragen), bv. radio, lama, agenda, kano | B |
| Tekstsoorten | 4 stukjes met elk 3 vragen (L3 en L4) | B |

Dat zijn ongeveer 85 nieuwe rijen. Een paar honderd kan ook (zie vraag 2): schrijven gaat snel, goed nakijken is het werk.

## Hoe het in de code past
- `kern/kaartjes.py` blijft de basis. `Kaartjes.alle()` geeft de geschreven kaartjes én de uitgeschreven sjablonen.
- Nieuw: `kern/kaartjesmaker.py` (sjabloon × tafereel → kaartjes) en `inhoud/taal/zinsontleding/taferelen.json`.
- Alles wordt vooraf uitgeschreven, niet per vraag verzonnen. De lijst is dus eindig: een test overloopt **elke** zin.
- Vaste ids (`sz/<sjabloon>.<tafereel>`), nooit hernoemen: de herhaalbak onthoudt ze. Bestaande ids blijven. Geen
  migratie, geen wijziging aan het menu.

## Bewaking (tests)
- Elk onderwerp van Taal: minstens 30 verschillende vragen per leerjaar, en bij sjablonen minstens 6 patronen. Een
  onderwerp dat bewust een kleine lijst heeft, staat met de reden in de test.
- Elke rij: alle velden, geen dubbele id of vraag, het juiste antwoord niet bij de foute, past in 80×24.
- Elke uitgeschreven zin: een hoofdletter, het juiste leesteken, en het antwoord dat bij het sjabloon hoort.

## Fasen
| Fase | Versie | Wat |
|---|---|---|
| K1 | 1.2.1 | De kaartjesmaker met taferelen, Soorten zinnen, de tests |
| K2 | 1.2.2 | De matrix voor Zinnen verbinden en Taal en mensen |
| K3 | 1.2.3 | De matrix voor Tekst ordenen, Leenwoorden en Tekstsoorten; de test op 30 voor heel Taal; #158 dicht |
| later | januari | Frans (#226): de regelonderwerpen met A, de rest met B; een eigen werkbestand |

Per fase: een pull request met de volledige lijst van nieuwe vragen, zodat de ontwikkelaar er een steekproef uit leest.

## Open vragen voor de ontwikkelaar
1. **Mag de aanpak zo?** Regels met sjablonen, betekenis met de matrix. *Aanbeveling: ja.*
2. **Hoeveel?** 30 per leerjaar (± 85 rijen), of meteen 60 (± 300 rijen, meer nakijkwerk). *Aanbeveling: 30, en alleen
   verder waar kinderen het vaak oefenen.*
3. **Wie kijkt na?** Claude schrijft, een aparte reviewer-agent leest elke rij zonder het antwoord te zien en lost ze zelf
   op; waar die iets anders antwoordt, wordt de rij herschreven of geschrapt. Daarna leest de ontwikkelaar er 20 per fase.
   *Aanbeveling: ja.*
4. **Een foute vraag die later terugkomt** (Herhalen): dezelfde zin, of hetzelfde patroon met een ander tafereel?
   *Aanbeveling: dezelfde zin, zoals nu; dan verandert er niets aan Herhalen.*

## Niet nu
- Het leesteken verraadt nu het antwoord bij Soorten zinnen (? = vragend). Een moeilijkere vorm zonder leesteken is een
  idee voor later.
- De vreemde combinaties in de zinnenmachine zelf (Zinsontleding, Woordsoorten): de taferelen kunnen daar later ook helpen.
