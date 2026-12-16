# Spiegelen, symmetrie, verschuiven, draaien, congruent en gelijkvormig

**Status:** gebouwd tot en met 0.54.0 (W9), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
**Vak › domein:** Wiskunde › Meetkunde (nieuw onderwerp) · **Leerjaren:** L1–L6 · **Op.stap:** Meetkunde ›
Meetkundige transformaties (verschuiven en draaien, spiegelingen, schaalbegrip); Meetkundige relaties (gelijke vorm
en/of grootte, symmetrie) · **Minimumdoelen:** 4-2.4.x (verschuiving, draaiing, spiegeling; spiegelen op geruit
papier; symmetrieassen), 6-2.4.x (vergroten/verkleinen; spiegelen om een as; congruent, gelijkvormig)

## Waarom
Niets in het programma. In de terminal past dit goed: **een figuur op ruitjes spiegelen** is een raster waarin het kind
vakjes aanklikt, net als de schatkaart en het honderdveld. Op.stap bouwt het op van spiegelbeelden herkennen (L1–L2)
tot spiegelen op geruit papier (L4), symmetrieassen (L4–L5), congruent en gelijkvormig (L5), vergroten met een vaste
verhouding (L5) en alle transformaties benoemen (L6).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L1–L2 | symmetrie in eenvoudige figuren | spiegelbeelden herkennen |
| L3 | – | gelijke vorm en grootte bij verschuiven, draaien, spiegelen |
| L4 | origineel, beeld, spiegelbeeld, spiegelas | verschuiving, draaiing, spiegeling herkennen; spiegelen om een as op ruitjes; symmetrieassen tekenen; + verschuiving tekenen |
| L5 | verschuiving, draaiing, spiegeling, vergroting, verkleining; congruent, gelijkvormig; (a)symmetrisch, symmetrieas | spiegelen met de eigenschappen; congruente en gelijkvormige figuren tekenen; vergroten/verkleinen met een vaste verhouding |
| L6 | transformatie als verzamelnaam (ook projectie) | transformaties benoemen; + draaiing tekenen |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Spiegel op het rooster | een figuur links van een verticale (of schuine) as: kleur het spiegelbeeld |
| Hoeveel symmetrieassen? | een vierkant (4), een rechthoek (2), een letter A (1) |
| Wat gebeurde er? | figuur en beeld: verschoven, gedraaid of gespiegeld? |
| Congruent of gelijkvormig? | 2 driehoeken op het rooster |
| Vergroten | vergroot de figuur 2 keer (elk lijnstuk 2 keer zo lang) |
| Verschuiven | 3 vakjes naar rechts en 2 naar boven |

## Leerstof
- **Spiegelen:** elk punt komt even ver aan de andere kant van de as, op een lijn loodrecht op de as.
- **Symmetrie:** als je de figuur op de as plooit, vallen de helften op elkaar.
- **Congruent** = zelfde vorm en grootte; **gelijkvormig** = zelfde vorm, andere grootte.
- **Vergroten met factor 2:** alle lengtes × 2, de hoeken blijven gelijk.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `sp_verschoven` | schuift de figuur over de as in plaats van te spiegelen | "In een spiegel draait links en rechts om." |
| `sp_afstand` | spiegelt maar niet even ver van de as | "Tel de vakjes tot de as: aan de andere kant evenveel." |
| `sp_rechthoek_diagonaal` | een rechthoek heeft 4 symmetrieassen | "Plooi op de diagonaal: vallen de helften op elkaar?" |

## Gekozen
- (nog niets)

## Open vragen
1. **Het rooster:** hergebruik van `terminal/rooster.py` (bestaat voor oppervlakte). **Aanbeveling:** ja; eerst
   verticale en horizontale assen, schuine assen (45°) op Moeilijk.
2. **Draaien** (een kwartslag om een punt) is moeilijker te tonen. **Aanbeveling:** alleen herkennen, niet tekenen.

## Fasen
Pas als alles gekozen is.
