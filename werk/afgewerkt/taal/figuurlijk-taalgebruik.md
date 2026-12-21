# Figuurlijk taalgebruik: uitdrukkingen, spreekwoorden, beeldspraak

**Status:** afgewerkt: gebouwd in T6 · 0.60.0 (therif0/leeravontuur#148) en 0.60.1 (therif0/leeravontuur#149). Uit het
leerplan Op.stap; de keuzes staan in `docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Woordenschat (grijs; het menu noemt "uitdrukkingen, spreekwoorden") · **Leerjaren:** L3–L6 ·
**Op.stap:** Woordenschat (figuurlijke betekenis; figuurlijk taalgebruik); Schrijven › figuurlijk taalgebruik in de
formulering · **Minimumdoelen:** 4-1.4.3 (figuurlijk taalgebruik), 6-1.2.15 en 6-1.4.3 (figuurlijk taalgebruik
gebruiken)

## Waarom
*Hij heeft een hart van goud. Zij liep de kat uit de boom.* Op.stap: weten dat iets niet letterlijk bedoeld is en de
figuurlijke betekenis vinden (L3), figuurlijk taalgebruik herkennen in teksten (L4), het zelf gebruiken (L5–L6).
`docs/taal.md` plant uitdrukkingen (Normaal) en spreekwoorden (Moeilijk).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L3 | weten dat een uitdrukking niet letterlijk bedoeld is; de betekenis vinden |
| L4 | figuurlijk taalgebruik herkennen in teksten |
| L5–L6 | het zelf gepast gebruiken bij het schrijven |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Wat betekent het? | *de kat uit de boom kijken* = (eerst afwachten · een kat redden · naar boven kijken) |
| Letterlijk of figuurlijk? | *Hij had vlinders in zijn buik.* |
| Vul aan | *Zo koppig als een ▢* (ezel) |
| Kies de uitdrukking | Tom vertelt een geheim door → *Hij ▢* (*klapt uit de school*) |

## Leerstof
- **Letterlijk** = het gebeurt echt. **Figuurlijk** = het is een beeld (*vlinders in je buik* = zenuwachtig of
  verliefd).
- Een lijst van de uitdrukkingen per leerjaar met hun betekenis.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fg_letterlijk` | kiest de letterlijke betekenis | "Gebeurt dat echt? Wat wil de zin eigenlijk zeggen?" |

## Gekozen (Claude, zelfstandig, 12/12/2026; de ontwikkelaar kijkt na)
- Een onderwerp **Uitdrukkingen en spreekwoorden** in Woordenschat (`taal.woordenschat.uitdrukkingen`), altijd kiezen.
- Soorten en leerlijn: L3 *betekenis* (de uitdrukking in een zin) en *letterlijk of figuurlijk*; L4 + *vergelijking*
  (zo koppig als een …) en *kies* (welke uitdrukking past bij het verhaaltje); L5 + *spreekwoord* (wat betekent het);
  L6 + *aanvullen* (maak het spreekwoord af). Het nieuwste leerjaar komt dubbel zo vaak.
- De lijst (`inhoud/taal/woordenschat/uitdrukkingen.json`): 188 kaartjes (±80 uitdrukkingen, 28 spreekwoorden, 24
  vergelijkingen), met Vlaamse uitdrukkingen (*zijn kat sturen*, *zijn plan trekken*, *een bok schieten*, *iemand een
  loer draaien*, *op je twee oren slapen*, *de pijp aan Maarten geven*). Nagekeken door een reviewer-agent (27 punten,
  alle aangepast). Minder dan ±150 + ±50: kwaliteit boven aantal; uitbreiden kan later in de lijst.
- Denkfouten: `fg_letterlijk` ("Gebeurt dat echt? Wat wil de zin eigenlijk zeggen?"), `fg_figuurlijk` (een echte
  gebeurtenis als beeld gezien), `fg_verkeerde_uitdrukking` (een bestaande uitdrukking met een andere betekenis).
- De Leerstof en de tips gebruiken voorbeelden die op geen kaartje staan (*de kat in het donker knijpen*, *zo koud als
  ijs*, *Wie zoet is, krijgt lekkers*); een test bewaakt dat.
- Schrijven met figuurlijk taal (L5–L6) valt buiten het plan: vrij schrijven is niet na te kijken (#144).

## Open vragen
1. **De lijst:** welke uitdrukkingen kent een Vlaams kind in L3–L6? Er zijn Vlaamse en Nederlandse varianten.
   **Aanbeveling:** een nagekeken lijst van ±150 uitdrukkingen en ±50 spreekwoorden, met een Vlaams voorbeeld; de
   ontwikkelaar kijkt na.

## Fasen
Pas als alles gekozen is.
