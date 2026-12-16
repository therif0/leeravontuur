# Logica en verzamelingen: sorteren, Venndiagram, waar of niet waar

**Status:** gebouwd in 0.51.0 (W6), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Meetkunde (nieuw onderwerp) · **Leerjaren:** L1–L6 · **Op.stap:** Meetkunde › Logica en
verzamelingen (classificeren, uitspraken, begrippen en notaties) · **Minimumdoelen:** 4-2.4.x (verzameling,
deelverzameling, Venndiagram; waar/niet waar met (tegen)voorbeelden), 6-2.4.x (doorsnede; alle, niet alle, juist één,
geen, ten minste, ten hoogste; classificeren volgens meerdere criteria)

## Waarom
Niets in het programma. Het is denkwerk dat bij veel andere onderwerpen terugkomt (classificeren van figuren, "is het
deelbaar door 2 en door 3?"). In de terminal goed te tonen: een Venndiagram met 2 cirkels en getallen of woorden om
in te plaatsen.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L1 | als … dan … | sorteren op 1 of 2 eigenschappen |
| L3 | verzameling; behoort (niet) tot; waar, niet waar; Venndiagram | bepalen of iets tot een verzameling behoort; een uitspraak nagaan met (tegen)voorbeelden |
| L4 | deelverzameling; sommige, geen enkele; en, of, niet | idem met deelverzamelingen |
| L5 | doorsnede; als … dan … | classificeren volgens meerdere criteria; logische woorden in situaties; uitspraken over meetkundige begrippen |
| L6 | alle, niet alle, juist één, geen, ten minste, ten hoogste | idem |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Venndiagram invullen | getallen 1–30 in "deelbaar door 2" en "deelbaar door 3": waar komt 12? (in de doorsnede) |
| Waar of niet waar | "Alle even getallen zijn deelbaar door 4." Zoek een tegenvoorbeeld. |
| Logische woorden | "Ten minste 3 kinderen hebben een hond." Er zijn er 5: klopt het? |
| Sorteren met 2 criteria | een tabel (groot/klein × rond/hoekig): waar hoort deze figuur? |
| Als … dan … | "Als een getal eindigt op 0, dan is het deelbaar door 5." Omgekeerd ook? |

## Leerstof
- **Doorsnede:** het stuk waar 2 cirkels overlappen: het hoort bij allebei.
- **Een tegenvoorbeeld** is genoeg om te bewijzen dat "alle" niet waar is.
- **Ten minste 3** = 3 of meer; **ten hoogste 3** = 3 of minder; **juist één** = precies 1.
- **Als … dan …** werkt niet altijd omgekeerd.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `lv_doorsnede_vergeten` | zet 12 in één cirkel | "12 is deelbaar door 2 én door 3." |
| `lv_ten_minste` | ten minste 3 ↔ ten hoogste 3 | "Ten minste = niet minder dan." |
| `lv_omgekeerd` | "als … dan" ook omgekeerd waar | "Eindigt elk getal dat deelbaar is door 5 op 0? Denk aan 15." |

## Gekozen
- (nog niets)

## Open vragen
1. **Plaats in het menu:** Meetkunde (zoals Op.stap) of bij Getallen? **Aanbeveling:** Meetkunde, een onderwerp
   "Logica"; de oefeningen gebruiken getallen en figuren door elkaar.

## Fasen
Pas als alles gekozen is.
