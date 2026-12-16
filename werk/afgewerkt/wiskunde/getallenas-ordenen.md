# Getallenas, vergelijken, ordenen en tellen met sprongen

**Status:** gebouwd in 0.46.0–0.47.0 (W1–W2), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Getallen › Getallenlijn (bestaat) · **Leerjaren:** L1–L6 · **Op.stap:** Getallenkennis ›
Natuurlijke getallen › "een getal interpreteren als een rangorde" en "hoeveelheid" (tellen met sprongen) ·
**Minimumdoelen:** 4-2.1.x (vergelijken, ordenen, sprongen), 6-2.1.x · **Zie ook:** [rekentaal.md](../../wiskunde/rekentaal.md)
(*Voor en na bij getallen*: 3T voor 899)

## Waarom
✔ `wiskunde.getallen.getallenlijn` heeft aflezen, aanduiden met inzoomen, sprongen en (L5–L6) temperatuur. Wat Op.stap
nog vraagt:
- **vergelijken en ordenen** met <, >, = (L1–L3), ≤ en ≥ (L4), en een rij getallen ordenen;
- **tellen met sprongen** die bij elk jaar horen: L3 25, 50, 100, 125 · L4 250, 500, 1 000 · L5 10 000, 100 000 ·
  L6 1 miljoen tot 1 miljard;
- **voor en na** met E, T, H, D als eenheid (rekentaal.md).

## Wat het kind moet kennen en kunnen
| Leerjaar | Getallenas | Sprongen |
|---|---|---|
| L1 | tot 20 | per 1; + per 2 en 5 |
| L2 | tot 100 | per 1 tot 10 (tafels) |
| L3 | tot 1 000 | per 25, 50, 100, 125; + 20, 250 |
| L4 | tot 10 000; ≤, ≥ | per 250, 500, 1 000 |
| L5 | tot 1 000 000 | per 10 000, 100 000 |
| L6 | tot 10 miljard | per 1 miljoen, 10 miljoen, 100 miljoen, 1 miljard |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Aflezen en aanduiden | welk getal staat bij de pijl? | ✔ |
| Vergelijken | 7 099 ▢ 7 909 | nieuw |
| Ordenen | zet van klein naar groot: 4 050 · 4 500 · 4 005 · 5 400 (sleep of typ de volgorde) | nieuw |
| Telrij met sprongen | 375, 500, 625, ▢, ▢ | ◐ (sprong bestaat, de reeks niet) |
| Zoek de sprong | 2 250, 2 500, 2 750: de sprong is ▢ | nieuw (rekentaal.md) |
| Voor en na | 3 T voor 899 = ▢ · 1 H na 4 950 = ▢ | nieuw (rekentaal.md) |
| Dichtst bij | welk getal ligt het dichtst bij 5 000: 4 890 of 5 120? | nieuw |

## Leerstof
- **Vergelijken van grote getallen:** eerst het aantal cijfers, dan van links naar rechts het eerste cijfer dat
  verschilt.
- **Voor = links = minder**, **na = rechts = meer** op de getallenas.
- **Een getallenas aflezen:** zoek eerst hoeveel één streepje is (verschil tussen 2 getallen : aantal stukjes).

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `ga_eerste_cijfer` | 999 > 1 000 ("9 is groter dan 1") | "Tel eerst de cijfers: 1 000 heeft er 4." |
| `ga_streepje` | leest elk streepje als 1 terwijl het 25 is | "Hoeveel is één stapje? Kijk naar 2 getallen die er staan." |
| `ga_voor_na` | 3 T voor 899 → 929 | "Voor is links op de getallenas: minder." |

## Gekozen
- (nog niets)

## Open vragen
1. **Ordenen:** slepen met de muis of de volgorde typen (B, D, A, C)? **Aanbeveling:** beide (één codepad: pijltjes om
   te verschuiven, de muis doet hetzelfde).
2. **Voor en na** hier of in het domein Rekentaal van rekentaal.md? **Aanbeveling:** volg de keuze in rekentaal.md;
   dit bestand neemt dan alleen vergelijken, ordenen, reeksen en "dichtst bij".

## Fasen
Pas als alles gekozen is.
