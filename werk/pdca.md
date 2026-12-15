# PDCA naar 1.0.0: elke module nagekeken en beschreven

**Status:** in aanbouw (Claude, zelfstandig, 15/12/2026; hoort bij het goedgekeurde plan van 12/12) · **Branch:** per
module `pdca-<n>-<module>` · **Hoort bij:** [autonoom.md](autonoom.md), issue therif0/leeravontuur#141

## Hervatten
- **Nu:** module 1 (Wiskunde 1, 0.99.2) op `pdca-1-wiskunde`: PR, samenvoegen bij groene CI; daarna module 2.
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

## Module 0 · de basis (0.99.1)
- [x] Inventaris: Venster, titel, Wie ben jij?, hoofdmenu (▶ Verder met Eerst herhalen, Herhalen, 3 vakken,
  Leerstof, avatar, winkel, Zeg het ons, Stoppen), vak › domein › onderwerp met toetsen, Hoe moeilijk?, het
  oefenscherm (Vraag, Klad, Tip, Leerstof, Maatje), F1, Tab, F3 Rustig, tweede kans, reeks, resultaat, F/G, punten.
- [x] tmux 80×24 (toetsen en muis), 120×40, `--ascii` (0 tekens buiten ASCII).
- [x] Opgelost: Hoeken toonde sinds 0.68 "Typ het woord" i.p.v. scherp, recht … (dubbele sleutel in HINTS, nu met
  een test op alle dicts in de kern); ▶ Verder "waar spreekt men frans?" → "Frans"; "1 seconden" → "1 seconde".
- [x] Issue: #185 (de hint "Kommagetal? … Negatief? …" ook waar dat niet kan).
- [x] Handleiding: het begin herschreven (hoofdmenu, toetsen per onderwerp, het oefenscherm, F1, F3, tweede kans);
  de "Let op"-melding vervangen door "Bezig". Schermafdrukken basis-* en werkwijze-* opnieuw;
  `docs/tools/scenarios.py` volgt de menu's van nu (wiskunde(), oefen(), OPNIEUW).

## Module 1 · Wiskunde 1 (0.99.2)
- [x] Inventaris: Getallen (4), Hoofdrekenen (6, waarvan Gemengd alleen T/Z), Cijferen (4), Breuken (6), Procenten
  (4), Meten-omzetten (7, met H = tabel-oefening); per onderwerp de soorten vragen per leerjaar (steekproef uit de kern).
- [x] Steekproef 300 vragen per onderwerp × leerjaar: geen crash, geen vraag met twee juiste antwoorden.
- [x] Schermafdrukken van de 6 pagina's opnieuw en bekeken (tmux 80×24); staartdeling Makkelijk nagekeken in tmux.
- [x] Opgelost:
  - cijferen op 80×24: de tip (F1) toonde maar één rij ("… schrijf 3 en"); nu wijkt de Leerstof als een open tip
    niet past, zoals bij de uitleg (ook bij een gewone vraag);
  - breuken: de balken toonden 2/8 als 1/4 (vergelijken, gelijknamig optellen); "Vereenvoudig: 97/100 = 97/100"
    weg; "Vergelijk de tellers: 2 = 2, dus …";
  - het maatje zei "Bijna!" bij elk fout antwoord (ook 1 voor 2 000 030): nu "Kop op!".
- [x] Handleiding: de 6 pagina's (Waar, F1, de toetsen, de volgorde van het menu, Leerstof, de vragen van nu,
  Meten met H, staartdeling per niveau, snel rekenen met T/Z).

## Keuzes (Claude)
- De structuurkaart (#176) wordt niet per module bijgewerkt maar één keer op het einde (module 6): elke module
  verandert regelnummers en de kaart zou telkens weer verouderen. Met een eenmalig script in de kladmap, niet in de
  repo (de vader wil geen onderhoudsscript).
- Eén PR per module, zodat de vader per stuk kan nalezen.
- Geen nieuwe functies in de PDCA; wat ontbreekt, wordt een issue.
- Na de PDCA: #180 (Frans in het Frans), eerst een werkbestand en een voorstel.
