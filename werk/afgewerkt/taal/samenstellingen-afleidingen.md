# Woordvorming: samenstellingen, afleidingen, grondwoord, voor- en achtervoegsel

**Status:** afgewerkt: gebouwd in T5 · 0.59.0 (therif0/leeravontuur#147). Uit het leerplan Op.stap; de keuzes staan in
`docs/taal.md` en op [de kaart van Taal](../../taal/README.md).
**Vak › domein:** Taal › Woordenschat of Spelling (grijs) · **Leerjaren:** L2–L6 · **Op.stap:** Taalsysteem › Woorden –
woordvorming; Woordenschat (samenstellingen, afleidingen); Schrijven › Correct schrijven (samenstellingen; woorden met
voor- en achtervoegsels) · **Minimumdoelen:** 4-1.4.1 (samenstellingen en afleidingen), 4-1.4.9 (woordvorming),
6-1.4.7 (grondwoord, voor- en achtervoegsel, verkleinwoord, stam, uitgang, infinitief)

## Waarom
Woordvorming helpt bij 3 dingen tegelijk: een moeilijk woord **begrijpen** (*onbetaalbaar* = niet te betalen), het
**lezen** en het **spellen** (*boekkast* met 2 k's). Op.stap: samenstellingen (L2), afleidingen (L3), grondwoord,
voorvoegsel, achtervoegsel (L5). Niets hiervan zit in het programma.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L2 | samenstelling | herkennen; de betekenis afleiden (*fietsbel*); eenvoudige samenstellingen spellen |
| L3 | afleiding; woorden bestaan uit woorddelen | betekenis van een afleiding afleiden; samenstellingen met dezelfde medeklinker spellen (*boekkast, handdoek*) |
| L4 | – | woordvorming gebruiken om te begrijpen, te lezen en te spellen |
| L5 | grondwoord, voorvoegsel, achtervoegsel | ermee de betekenis afleiden en spellen (*ont-, ver-, be-, -baar, -loos, -heid*) |
| L6 | (+ stam, uitgang, infinitief: zie Werkwoordspelling) | idem |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Plak de woorden | hand + doek = ▢ (*handdoek*: 2 d's) |
| Splits de samenstelling | *zonnebril* = ▢ + ▢ |
| Grondwoord zoeken | *onvriendelijk* → grondwoord ▢, voorvoegsel ▢, achtervoegsel ▢ |
| Wat betekent het? | *onbreekbaar*: (kan niet breken · is al gebroken · breekt snel) |
| Maak een woord | *-loos* bij *hoop* → ▢ |

## Leerstof
- **Samenstelling** = 2 woorden aan elkaar; het laatste woord zegt wat het is (*een fietsbel is een bel*).
- **Bij het plakken verdwijnt geen letter:** *boek + kast = boekkast*.
- **Afleiding** = een woord met een stukje ervoor of erachter dat alleen geen woord is.
- **Voorvoegsels:** be-, ge-, her-, ont-, ver-, on- (niet). **Achtervoegsels:** -baar, -loos, -heid, -ig, -lijk, -ing, -er.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `wv_letter_weg` | *boekast* | "Boek + kast: geen letter valt weg." |
| `wv_kern` | *een fietsbel is een fiets* | "Het laatste woord zegt wat het is." |

## Gekozen (Claude, zelfstandig 12/12/2026; de ontwikkelaar kijkt na in de PR)
- Vraag 1 en 2: de aanbevelingen (de ontwikkelaar 9/12, vraag 10): in **Woordenschat**, de tussenletters op Moeilijk.
- **Onderwerp** `taal.woordenschat.woorden_maken` "Woorden maken" (prefix `wv`), lijst
  `inhoud/taal/woordenschat/woorden_maken.json` (dezelfde kaartjes als Synoniemen en tegenstellingen).
- **Soorten:** plakken (typen: *hand + doek*; L3) · wat is het? (*een fietsbel is een …*; kiezen; L3) · wat betekent
  het? (*onbreekbaar*; kiezen; L4) · grondwoord, voor- en achtervoegsel aanwijzen (kiezen, alleen woorden met één
  voor- of achtervoegsel, zodat het grondwoord eenduidig is; L5) · maak een woord (typen: *hoop + -loos*, de spelling
  verandert soms; L5) · tussenletters -en- en -s- (kiezen tussen 2 vormen; L6).
- Denkfouten: `wv_letter_weg` (*handoek*), `wv_kern`, `wv_spelling` (*hoopeloos, zonig*), `wv_grondwoord`,
  `wv_tussen_n` (*pannekoek*), `wv_tussen_s` (*stadshuis*).

## Open vragen
1. **Tussenletters** (*-s-*, *-en-*: *zonnebril, pannenkoek*) staan niet apart in Op.stap, maar zijn een bekende
   valkuil. **Aanbeveling:** meenemen op Moeilijk, met de regel uit de Woordenlijst.
2. **Waar in het menu:** Woordenschat (betekenis) of Spelling (schrijven)? **Aanbeveling:** Woordenschat, met een
   spellingsoort erbij.

## Fasen
Pas als alles gekozen is.
