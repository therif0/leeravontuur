# PDCA naar 1.0.0: elke module nagekeken en beschreven

**Status:** in aanbouw (Claude, zelfstandig, 15/12/2026; hoort bij het goedgekeurde plan van 12/12) · **Branch:** per
module `pdca-<n>-<module>` · **Hoort bij:** [autonoom.md](autonoom.md), issue therif0/leeravontuur#141

## Hervatten
- **Nu:** module 0 (de basis).
- Per module één PR (0.99.x, herstelversie, geen tag); 1.0.0 is de keuze van de vader.

## Wat en waarom
Dit is het **handleidingproject** uit CLAUDE.md: alle functies volledig getest en de handleiding voor kind, ouder en
coach in één keer herschreven. Taal en Frans zijn af (0.99.0); de handleiding toont nog de menu's van 0.19 en
84 onderwerpen staan in `NOG_TE_BESCHRIJVEN`.

## Werkwijze per module (Plan, Do, Check, Act)
1. **Plan:** een afvinkbare inventaris van de module: elk scherm, elk onderwerp × niveau × vorm, elke toets en
   klikzone, de spiekbrieven en denkfouten.
2. **Do:**
   - een tmux-tour op 80×24 met toetsen en muis (elk onderwerp minstens één vraag: juist, fout, tweede kans, F1,
     Tab, Leerstof);
   - steekproef op 120×40 en met `--ascii`;
   - op een kopie van echte gegevens (`fouten.log` mag niet groeien).
3. **Check:**
   - wat blokkeert (crash, verkeerd nakijken, onbruikbaar scherm): meteen oplossen in de module-branch;
   - de rest: een GitHub-issue;
   - de structuurkaart (`leeravontuur structuur/`, #176) voor de bestanden van de module bijwerken.
4. **Act:**
   - de handleidingpagina's van de module (wat het leert, keuzes, hoe, denkfouten; voor ouder én coach);
   - schermafdrukken opnieuw (`docs/tools/scenarios.py` → huidige menu's);
   - de ids van de module uit `NOG_TE_BESCHRIJVEN`;
   - de kleine issues van de module oplossen.
   - Bewijs: suite, aapjestest (lange bij code), `docs/tools/handleiding.py`, CI groen. Dan samenvoegen.

## Modules
| # | Module | Inhoud |
|---|---|---|
| 0 | Basis | starten, venster, kind kiezen, hoofdmenu (3 vakken), bediening, niveaus, werkwijze, reeks, punten; de "Let op"-melding weg |
| 1 | Wiskunde (1) | eenheden, hoofdrekenen, getallen, cijferen, breuken, procenten |
| 2 | Wiskunde (2) | tijd/geld/snelheid, meten, meetkunde, data, vraagstukken |
| 3 | Taal | 33 onderwerpen, nieuw deel 3 in de handleiding |
| 4 | Frans | 49 onderwerpen, nieuw deel 4 (met wat de Fransen anders zeggen) |
| 5 | De rest | Gemengd, Herhalen, snelrekenen, avatar en winkel, spiekbrieven, opties, ouderdeel, licentie, startargumenten, problemen oplossen |
| 6 | Eindverslag | wat er is, keuzes om na te kijken, top 5 om met de zoon te testen; voorstel 1.0.0 |

## Keuzes (Claude)
- Eén PR per module, zodat de vader per stuk kan nalezen.
- Geen nieuwe functies in de PDCA; wat ontbreekt, wordt een issue.
- Na de PDCA: #180 (Frans in het Frans), eerst een werkbestand en een voorstel.
