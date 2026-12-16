# Bewerkingen begrijpen: betekenis, eigenschappen, rekenvolgorde en haakjes

**Status:** gebouwd in 0.47.0–0.48.0 (W2–W3), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Hoofdrekenen (nieuw onderwerp) · **Leerjaren:** L1–L6 · **Op.stap:** Bewerkingen ›
Overkoepelend deel (begripsvorming, wiskundige conventies, eigenschappen van en relaties tussen bewerkingen,
begrippen) · **Minimumdoelen:** 4-2.2.x (betekenissen, gelijkheidsteken, rekenvolgorde, haakjes, eigenschappen),
6-2.2.x (volgorde van bewerkingen, D = d × q + r)

## Waarom
Het programma laat sommen uitrekenen, maar vraagt nergens **wat** een bewerking betekent of **welke regel** geldt.
Op.stap zet dat in elk leerjaar:
- een **situatie omzetten naar een bewerking** en omgekeerd (een rekenverhaal bij 24 : 6);
- het **gelijkheidsteken** juist gebruiken (niet 5 + 3 = 8 + 2 = 10);
- **rekenvolgorde en haakjes** (L1–L5 links naar rechts; L6 de volgorde van bewerkingen);
- de **eigenschappen**: wisselen, schakelen, verdelen (distributiviteit), 0 en 1;
- de **namen**: som, verschil, product, quotiënt, termen, factoren, aftrektal, aftrekker, deeltal, deler, rest.

## Wat het kind moet kennen en kunnen
| Leerjaar | Kennen | Kunnen |
|---|---|---|
| L1 | + en − als erbij/eraf, samen, vergelijken; 0 bij + en −; wisselen bij +, niet bij −; + en − zijn omgekeerd | situatie ↔ som; = juist gebruiken; tussenstappen noteren |
| L2 | × als keer, rooster, vergelijken ("3 keer zoveel"); : als verdelen en "hoeveel keer gaat het erin"; rest; 0 en 1 bij × en :; wisselen bij ×, niet bij :; haakjes doorbreken de volgorde | rest handelend bepalen |
| L3 | aftrekker, aftrektal, vermenigvuldiger, vermenigvuldigtal, deler, deeltal, opgaande deling; schakelen bij ×; distributiviteit | de rest bepalen |
| L4 | neutraal element (0 bij +, 1 bij ×), opslorpend element (0 bij ×), compenseren, de schuine breukstreep / | situaties met kommagetallen |
| L5 | alle eigenschappen samen; som blijft gelijk (+ 3 bij de ene, − 3 bij de andere term), verschil blijft gelijk (bij beide + 3), product blijft gelijk (× 2 en : 2), quotiënt blijft gelijk (deeltal en deler × 10) | 'van' is 'maal' (1/4 van 20 = 1/4 × 20) |
| L6 | **volgorde van bewerkingen** (eerst haakjes, dan × en :, dan + en −); **D = d × q + r** | de volgorde toepassen |

## Oefeningen (voorstel)
| Oefening | Voorbeeld |
|---|---|
| Welke bewerking hoort bij het verhaal? | "4 rijen van 6 stoelen": 4 + 6 · 4 × 6 · 6 − 4 |
| Verzin het verhaal (meerkeuze) | bij 24 : 6, welk verhaal past? (verdelen of verhoudingsdeling) |
| Klopt het gelijkheidsteken? | 5 + 3 = 8 + 2 = 10: juist of fout? |
| Rekenvolgorde en haakjes | 20 − (8 − 3) = ▢ · L6: 4 + 3 × 5 = ▢ |
| Zet de haakjes | 6 + 4 × 2 = 20: waar komen de haakjes? |
| Eigenschap herkennen | 25 × 37 × 4 = 25 × 4 × 37: welke eigenschap? |
| Termen en factoren | in 48 : 6 = 8 is 48 het ▢ (deeltal) |
| Rest en D = d × q + r | 47 : 6 = 7 rest ▢ · controle: 6 × 7 + 5 = 47 |

## Leerstof
- **De namen** in één tabel: + (termen, som) · − (aftrektal, aftrekker, verschil) · × (factoren, product) ·
  : (deeltal, deler, quotiënt, rest).
- **= betekent "is evenveel als"**, aan beide kanten.
- **Volgorde:** zonder haakjes van links naar rechts; haakjes eerst. Vanaf L6: haakjes, dan × en :, dan + en −.
- **Wisselen mag** bij + en ×, **niet** bij − en :.
- **D = d × q + r**, en de rest is altijd kleiner dan de deler.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `bb_gelijk_ketting` | 5 + 3 = 8 + 2 = 10 als juist | "Links staat 8, rechts 10: dat is niet evenveel." |
| `bb_volgorde` | 4 + 3 × 5 = 35 (L6) | "Eerst × , dan +." |
| `bb_rest_te_groot` | 47 : 6 = 6 rest 11 | "De rest moet kleiner zijn dan 6: er kan nog een 6 bij." |
| `bb_wisselen_min` | 3 − 8 = 8 − 3 | "Bij min mag je niet wisselen." |

## Gekozen
- (nog niets)

## Open vragen
1. **Eén onderwerp** "Bewerkingen begrijpen" met soorten, of verdelen over Hoofdrekenen en Vraagstukken? **Aanbeveling:**
   één onderwerp in Hoofdrekenen; "situatie → bewerking" kan later ook in Vraagstukken (het plan-stapje bestaat al).
2. **Verhaal verzinnen** kan alleen als meerkeuze. **Aanbeveling:** meerkeuze met 3 verhalen uit een nagekeken lijst.

## Fasen
Pas als alles gekozen is.
