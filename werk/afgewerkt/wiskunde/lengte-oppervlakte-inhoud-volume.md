# Lengte, oppervlakte, inhoud en volume: maten, herleiden, schatten

**Status:** gebouwd in 0.50.0 (W5), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Meten (Lengte, Inhoud, Oppervlakte, Volume, Maten gemengd, Maten zelf kiezen bestaan) ·
**Leerjaren:** L1–L6 · **Op.stap:** Meten en metend rekenen › Meetinzichten en meetvaardigheden; Lengte –
oppervlakte – inhoud/volume (maateenheden, meten met standaardmaten, herleidingen, samengestelde grootheden) ·
**Minimumdoelen:** 4-2.3.x (lengte tot km, oppervlakte tot m², inhoud tot l; herleiden tot 10 000), 6-2.3.x (km², km³,
kl, ha; 1 dm³ = 1 l)

## Waarom
✔ De eenhedentabel (reeks, vrij, tabel) voor lengte, massa, inhoud, oppervlakte (L5) en volume (L6). Wat Op.stap meer
vraagt:
- **referentiematen en schatten** in elk leerjaar ("een deur is ongeveer 2 m"; "een emmer ongeveer 10 l") en de
  schatting naast de meting leggen;
- **een geschikt meetinstrument en een geschikte eenheid kiezen** (afstand Aalst–Gent in km, niet in cm);
- **inzichten**: hoe kleiner de eenheid, hoe groter het maatgetal; vergelijken kan alleen in dezelfde eenheid;
- **oppervlakte al in L4** (m², dm², cm²) en km² … mm² in L5 (de app: oppervlakte vanaf L5);
- **landmaten** ha, a, ca (L6) en **inhoud ↔ volume** (1 l = 1 dm³, 1 ml = 1 cm³; L6);
- **zinvol afronden** van een meetresultaat (L4, L6).

## Wat het kind moet kennen en kunnen
| Leerjaar | Lengte | Inhoud | Oppervlakte / volume | Herleiden |
|---|---|---|---|---|
| L1 | m; meten tot op 1 m; ook gebogen lijnen | l; tot op 1 l | – | – |
| L2 | + dm, cm; tot op 1 cm | + dl; tot op 1 dl | – | m, dm, cm; l, dl |
| L3 | + km, hm, dam; tot op 1 cm meten en tekenen; omtrek meten | + cl | – | met natuurlijke getallen tot 1 000 |
| L4 | + mm; tot op 1 mm | + ml | m², dm², cm²; grillige oppervlakte met rooster; volume met kubusjes | tot 10 000 en kommagetallen tot 1 h |
| L5 | – | kl, hl, dal … ml | km² … mm²; zelfde oppervlakte, andere omtrek | tussen alle gangbare eenheden |
| L6 | – | – | km³ … mm³; ha, a, ca; 1 dm³ = 1 l; referentiematen voor oppervlakte en volume | + landmaat ↔ m²; inhoud ↔ volume |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Herleiden | 3,45 km = ▢ m | ✔ |
| Welke eenheid past? | de lengte van een potlood: 17 ▢ (mm, cm, m, km) | nieuw |
| Referentiemaat / schatten | Hoe hoog is een deur? 2 dm · 2 m · 20 m | nieuw |
| Welk instrument? | de lengte van de speelplaats: lat, meetlint, rolmeter, kilometerteller | nieuw |
| Vergelijken in dezelfde eenheid | 1,2 m ▢ 95 cm | nieuw |
| Landmaten | 3 ha = ▢ m² · een voetbalveld is ongeveer ▢ ha | nieuw |
| Inhoud ↔ volume | een aquarium van 50 dm³ bevat ▢ l | nieuw |
| Zinvol afronden | de kast is 1,8347 m → ongeveer ▢ cm | nieuw |

## Leerstof
- **De eenhedentabel** (bestaat al): lengte en inhoud stap × 10, oppervlakte × 100 (2 kolommen per eenheid), volume
  × 1 000 (3 kolommen).
- **Referentiematen:** 1 cm = de breedte van je pink · 1 m = een grote stap · 1 km = ongeveer 12 minuten wandelen ·
  1 l = een melkpak · 1 m² = een groot vel karton · 1 ha = een plein van 100 m op 100 m (± een voetbalveld).
- **1 l = 1 dm³**, 1 ml = 1 cm³. **1 ha = 100 a = 10 000 m²**, 1 a = 100 m², 1 ca = 1 m².
- **Hoe kleiner de eenheid, hoe groter het getal:** 2 m = 200 cm.

## Denkfouten
De diagnose van Maten kent al de verkeerde richting en het verkeerde aantal stappen. Nieuw:
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `mt_opp_stap_10` | 3 m² = 30 dm² | "Bij oppervlakte is elke stap × 100: 300 dm²." |
| `mt_eenheid_onzin` | een potlood is 17 m | "Denk aan je pink: 1 cm. Hoeveel pinken is een potlood?" |
| `mt_vergelijk_getal` | 95 cm > 1,2 m ("95 is meer dan 1,2") | "Zet ze eerst in dezelfde eenheid." |

## Gekozen
- (nog niets)

## Open vragen
1. **Oppervlakte vanaf L4** (zoals Op.stap)? **Aanbeveling:** ja, met alleen m², dm², cm² in L4.
2. **Schatten en eenheid kiezen:** een nieuw onderwerp "Meten in het echt" in Meten, met een nagekeken lijst van
   voorwerpen en hun maten. **Aanbeveling:** ja; Claude schrijft de lijst, de ontwikkelaar kijkt ze na.
3. **Landmaten en inhoud ↔ volume** als soorten in de tabel (bestaat al per maat). **Aanbeveling:** een eigen maat
   "Landmaten" en een soort "inhoud ↔ volume" in Maten gemengd.

## Fasen
Pas als alles gekozen is.
