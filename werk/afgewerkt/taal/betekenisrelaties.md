# Woordenschat: synoniemen, tegenstellingen, trappen van vergelijking, overkoepelende woorden

**Status:** afgewerkt: gebouwd in T5 · 0.59.0 (therif0/leeravontuur#147); het woordenboek in T11 · 0.65.0
(therif0/leeravontuur#160). Uit het leerplan Op.stap; de keuzes staan in `docs/taal.md` en op [de kaart van
Taal](../../taal/README.md).
**Vak › domein:** Taal › Woordenschat (grijs; het menu noemt "synoniemen") · **Leerjaren:** L1–L6 · **Op.stap:**
Taalsysteem en taalgebruik › Woordenschat · **Minimumdoelen:** 4-1.4.2 (synoniemen, antoniemen, trappen van
vergelijking), 4-1.4.4–1.4.6 (woorden gepast inzetten; school- en vaktaal; woordleerstrategieën), 6-1.4.1
(hyponiemen), 6-1.4.3–1.4.4

## Waarom
Woordenschat staat grijs in het menu. Op.stap: synoniem (L2), antoniem (L3), trappen van vergelijking (L4),
hyponiem (L5: *roos, tulp* → *bloem*), en strategieën om een onbekend woord te begrijpen (de zin eromheen, het woord
splitsen, het vergelijken met een bekend woord, later een vreemde taal of een woordenboek).

## Wat het kind moet kennen en kunnen
| Leerjaar | Kunnen |
|---|---|
| L1 | school-, instructie- en vaktaal; met hulp de betekenis uit de context halen |
| L2 | synoniemen herkennen; nuanceverschillen (*lopen, rennen, slenteren*) |
| L3 | antoniemen; woorden kiezen die passen bij publiek en situatie |
| L4 | trappen van vergelijking (*groot, groter, grootst*); woorden genuanceerd gebruiken |
| L5 | hyponiemen en overkoepelende woorden; strategieën: vreemde taal, hulpbron (woordenboek) |
| L6 | idem, met hogere abstractie |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Synoniem | *blij* = (vrolijk · boos · moe) |
| Tegenstelling | *licht* (in *een lichte koffer*) ↔ ▢ (*zwaar*, niet *donker*) |
| Trappen | *goed, ▢, best* · *veel, meer, ▢* |
| Overkoepelend woord | *hamer, zaag, schroevendraaier* → ▢ (gereedschap) |
| Welk woord past niet? | *roos, tulp, eik, madelief* |
| Betekenis uit de zin | *De hond was zo uitgeput dat hij meteen in slaap viel.* uitgeput = ▢ |
| Nuance | Hij (liep · sloop · rende) op zijn tenen naar de koelkast. |

## Leerstof
- **Synoniem** = ongeveer hetzelfde. **Antoniem** = het tegenovergestelde (let op de betekenis in de zin: *licht*).
- **Trappen van vergelijking:** stellend (*groot*), vergrotend (*groter*), overtreffend (*grootst*); onregelmatig:
  *goed, beter, best* · *veel, meer, meest* · *weinig, minder, minst*.
- **Een onbekend woord:** lees de zin ervoor en erna · splits het woord · lijkt het op een woord dat je kent?

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `wd_betekenis_zin` | *licht* ↔ *donker* in "een lichte koffer" | "Wat betekent licht in deze zin: niet zwaar." |
| `wd_trappen_onregelmatig` | *goed, goeder, goedst* | "Goed is onregelmatig: beter, best." |

## Gekozen (Claude, zelfstandig 12/12/2026; de ontwikkelaar kijkt na in de PR)
- **Onderwerp** `taal.woordenschat.synoniemen` "Synoniemen en tegenstellingen" (prefix `wb`), een nagekeken lijst
  `inhoud/taal/woordenschat/betekenis.json`: elk kaartje heeft een id, een soort, een leerjaar, (meestal) een zin, het
  juiste antwoord en de foute keuzes met hun denkfout. De herhaalbak per kaartje.
- **Soorten:** synoniem, tegenstelling (altijd in een zin) en overkoepelend woord (kiezen; L3) · trappen (typen: *groot,
  groter, ___*) en welk woord hoort er niet bij (L4) · betekenis uit de zin en nuance (kiezen; L5–L6).
- **Kiezen, niet typen** bij synoniemen en tegenstellingen: er zijn bijna altijd meer juiste woorden. Typen alleen
  waar één antwoord juist is (de trappen; *grootst* en *grootste* zijn allebei goed).
- **De foute keuzes zijn denkfouten:** het omgekeerde (`wd_omgekeerd`), hetzelfde bij een tegenstelling
  (`wd_zelfde`), een andere betekenis van het woord (`wd_betekenis_zin`: *licht* ↔ *donker* bij een lichte koffer).
  Nooit een tweede woord dat ook juist kan zijn.
- **Generieke basis** `kern/kaartjes.py` (een onderwerp uit een nagekeken lijst van kaartjes), ook voor T6 en Frans.

## Open vragen
1. **De woordenlijsten:** synoniemen en tegenstellingen moeten nagekeken worden (er zijn veel randgevallen).
   **Aanbeveling:** een lijst met per paar het leerjaar en een voorbeeldzin; Claude schrijft, de ontwikkelaar kijkt na
   (zoals de zinnen van Zinsontleding).

## Fasen
Pas als alles gekozen is.
