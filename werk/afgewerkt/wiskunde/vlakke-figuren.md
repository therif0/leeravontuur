# Vlakke figuren: driehoeken, vierhoeken, veelhoeken, cirkel

**Status:** gebouwd in 0.51.0 (W6), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Meetkunde (nieuw onderwerp) · **Leerjaren:** L1–L6 · **Op.stap:** Meetkunde › Vormleer
(vlakke figuren, begrippen en notaties) · **Minimumdoelen:** 4-2.4.x (soorten driehoeken, vierhoeken, veelhoeken;
eigenschappen), 6-2.4.x (definities, classificeren, tekenen vanuit eigenschappen; notaties)

## Waarom
Meetkunde heeft nu Schatkaart, Hoeken en Schaal. Het grootste stuk vormleer ontbreekt: **figuren herkennen, benoemen,
hun eigenschappen kennen en ze classificeren**. In L5–L6 vraagt Op.stap ook **definities formuleren en beoordelen**
("een vierkant is een rechthoek met 4 gelijke zijden": juist?) en de **classificatie met verzamelingen** (elk vierkant
is een ruit en een rechthoek). Dat zit in elk werkblad van het 5de en 6de.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L1–L2 | driehoek, rechthoek, vierkant, cirkel; recht, gebogen, punt, lijn, hoek | herkennen, benoemen, sorteren (ook gedraaid, groot en klein); opdelen en samenstellen |
| L3 | vlakke figuur; zijde, hoekpunt; vier-, vijf-, zeshoek; scherpe, rechte, stompe hoek | eigenschappen over zijden en hoeken vaststellen; sorteren op eigenschappen; tekenen met lat en ruitjespapier |
| L4 | punt, rechte, lijnstuk, halfrechte, kromme; overstaande zijde, diagonaal; gelijkzijdige, gelijkbenige, rechthoekige, stomphoekige, scherphoekige driehoek; ruit, parallellogram, trapezium, (regelmatige) veelhoek | eigenschappen ook over de ligging van zijden (evenwijdig); opdelen en samenstellen (voorbereiding op formules) |
| L5 | notaties A, AB, [AB, [AB], Â, ∆ABC; hoogte, basis, schuine zijde; diagonaal, loodlijn; middelpunt, straal, diameter; definitie | eigenschappen van diagonalen; vierhoeken classificeren met verzamelingen (en, of, niet); definities van vierhoeken formuleren en verbeteren; cirkel met de passer; tekenen vanuit eigenschappen |
| L6 | ongelijkbenige driehoek, (on)regelmatige veelhoek; begrensd, onbegrensd | idem voor driehoeken en veelhoeken; + definities van vierhoeken met de diagonalen |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Welke figuur? | een getekende figuur (met blokjes of in het venster): kies de naam |
| Eigenschappen | Een ruit: 4 gelijke zijden? ja · 4 rechte hoeken? nee · diagonalen loodrecht? ja |
| Wie ben ik? | "Ik heb 4 zijden, 2 paar evenwijdig, 4 rechte hoeken, niet alle zijden even lang." |
| Juist of fout | "Elk vierkant is een rechthoek." · "Elke rechthoek is een vierkant." |
| Het stamboompje | sleep de vierhoeken in het schema: vierhoek › trapezium › parallellogram › rechthoek/ruit › vierkant |
| Definitie verbeteren | "Een rechthoek is een vierhoek met 2 rechte hoeken." Wat ontbreekt? |
| Soort driehoek | zijden 5, 5, 8 cm en een hoek van 100°: gelijkbenig en stomphoekig |

## Leerstof
| Vierhoek | Zijden | Hoeken | Diagonalen |
|---|---|---|---|
| trapezium | minstens 1 paar evenwijdig | – | – |
| parallellogram | 2 paar evenwijdig, overstaande even lang | overstaande gelijk | delen elkaar middendoor |
| rechthoek | idem | 4 rechte | even lang |
| ruit | 4 even lang | overstaande gelijk | loodrecht |
| vierkant | 4 even lang | 4 rechte | even lang en loodrecht |

- **Driehoeken** volgens de zijden (gelijkzijdig, gelijkbenig, ongelijkbenig) en volgens de hoeken (scherp-, recht-, stomphoekig).
- **Een definitie** zegt net genoeg om alleen die figuren te bedoelen.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `vf_gedraaid` | een gedraaid vierkant is "een ruit, geen vierkant" | "Draaien verandert niets: kijk naar de zijden en de hoeken." |
| `vf_vierkant_geen_rechthoek` | "een vierkant is geen rechthoek" | "Een rechthoek heeft 4 rechte hoeken. Heeft een vierkant dat?" |

## Gekozen
- (nog niets)

## Open vragen
1. **Figuren tekenen in de terminal:** met lijntekens (─│╱╲) zijn rechte en schuine zijden grof. **Aanbeveling:** de
   figuren in het klokvenster (tkinter) tekenen, met de terminal als reserve (een beschrijving in woorden of een grove
   tekening). Eerst een proef.
2. **Tekenen vanuit eigenschappen** (Op.stap: met lat en passer): niet mogelijk. **Aanbeveling:** vervangen door
   "kies de figuur die bij de eigenschappen past".

## Fasen
Pas als alles gekozen is.
