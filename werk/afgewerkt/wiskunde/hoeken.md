# Hoeken: soorten, meten en tekenen

**Status:** gebouwd in 0.51.0–0.52.0 (W6–W7), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Meetkunde › Hoeken (bestaat) · **Leerjaren:** L3–L6 · **Op.stap:** Meten en metend
rekenen › Hoekgrootte (begripsvorming, begrippen, maateenheden, lezen en noteren, tekenen) · **Minimumdoelen:** 4-2.3.x
(scherp, recht, stomp; vergelijken), 6-2.3.x (de graad; meten en tekenen tot op 1° met de geodriehoek)

## Waarom
✔ Hoeken (L4–L6): herkennen op een tekening en met graden, hoeken in een driehoek. Op.stap:
- begint in **L3** met scherpe, rechte en stompe hoeken, **vergelijken met een rechte hoek** en **ordenen**;
- een **hoek samenstellen** uit andere hoeken (L3);
- de **graad** als 1/90 van een rechte hoek en **meten met de geodriehoek** tot op 1° in **L5** (de app: graden al in L4);
- de gestrekte (180°) en volle hoek (360°) zijn een +doel (L6), de app heeft ze in L5 en L6.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L3 | scherp, recht, stomp | vergelijken, sorteren (met een rechte hoek), ordenen; hoeken samenstellen |
| L5 | graad (°); scherp < 90° < stomp | meten en tekenen met de geodriehoek tot op 1°; lezen en noteren |
| L6 | + gestrekte en volle hoek | + hoeken groter dan 180° |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Soort hoek | scherp, recht, stomp op een tekening | ✔ |
| Ordenen | zet 4 hoeken van klein naar groot | nieuw |
| Samenstellen | 2 rechte hoeken = een ▢ hoek | nieuw |
| Geodriehoek aflezen | een getekende geodriehoek op een hoek: ▢° (welke schaal: binnen of buiten?) | nieuw |
| Hoeken in een driehoek | 50° en 70°: de derde is ▢ | ✔ |

## Leerstof
- **Recht = 90°** (een hoekje van een blad). **Scherp < 90°**, **stomp tussen 90° en 180°**, gestrekt = 180°, vol = 360°.
- **Geodriehoek:** het nulpunt op het hoekpunt, de 0-lijn op één been, lees af aan de kant waar je bij 0 begint.
- **De 3 hoeken van een driehoek samen = 180°.**

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `hk_verkeerde_schaal` | leest 130° in plaats van 50° | "Begin bij de 0 die op het been ligt. Is de hoek scherp? Dan is hij kleiner dan 90°." |
| `hk_lange_benen` | vindt een hoek met lange benen groter | "De lengte van de benen telt niet: kijk hoe ver ze open staan." |

## Gekozen
- (nog niets)

## Open vragen
1. **De geodriehoek in de terminal** (een getekende schaal op een hoek): **Aanbeveling:** als afbeelding met halve
   blokjes is het te grof; liever in het klokvenster (tkinter) zoals de klok. Eerst nagaan of dat haalbaar is.

## Fasen
Pas als alles gekozen is.
