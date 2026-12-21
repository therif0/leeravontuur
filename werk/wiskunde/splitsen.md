# Splitsbenen: splitsen en aanvullen

**Status:** geparkeerd (de ontwikkelaar, 15/12/2026): komt later, met de uitbreiding naar een groter publiek (L1–L2).
Voorstel van 15/12 (de ontwikkelaar vroeg het, met een foto van twee splitskaartjes: 3 en 4 → ▢, 8 → 5 en ▢). Er wordt
niets gebouwd voor de ontwikkelaar "actie" zegt. · **Hoort bij:** [getallen-tot-100](getallen-tot-100.md) (het
splitshuisje voor L1–L2)

## Waarom
- Het programma heeft geen splitsoefeningen zoals op de kaartjes.
- "Splitsen" bestaat nu alleen als **rekenstrategie** (L3–L6):
  - in de uitleg van Optellen en aftrekken (47 + 38 = 47 + 30 + 8);
  - in *Slim × en : (splitsen)* (7 × 24 = 7 × 20 + 7 × 4).
- Het splitsbeen zelf is leerstof van het 1ste en 2de leerjaar:
  - splitsingen tot 10 **paraat** (Op.stap, minimumdoel 4-2.1.1), daarna tot 20 en tot 100;
  - die leerjaren zitten nog niet in het programma (`kern/leerjaren.py` begint bij het 3de; L1–L2 komt na de demo,
    `docs/koers.md`).
- Hetzelfde beeld werkt ook hoger op, als **aanvullen**:
  - 37 + ▢ = 100, 650 + ▢ = 1 000, 0,35 + ▢ = 1;
  - dat heeft het kind van nu (5de) nodig bij wisselgeld, compenseren en kommagetallen.
- Zo is het één onderwerp met één codepad. Komen L1–L2 er later bij, dan krijgt het alleen twee rijen in de leerlijn.

## Het scherm (80×24, schets)
Het splitsbeen zoals op het kaartje, in het vak **Vraag**:
```
   Welk getal past in het lege vak?

            ┌───────┐
            │   8   │
            └───┬───┘
            ╱       ╲
      ┌───────┐   ┌───────┐
      │   5   │   │   ?   │
      └───────┘   └───────┘
```
- Het kind typt het getal in het gewone antwoordvak.
- Klad (Tab), F1 = tip, dan de spiekbrief; bij een fout één tweede kans.
- Na het nakijken staat het getal in het lege vak, met de uitleg ernaast ("5 + 3 = 8").
- De schuine lijnen `╱ ╲` komen in `terminal/tekens.py`, met `/ \` voor `--ascii`.

## Soorten vragen (voorstel)
| Soort | Voorbeeld | Vanaf |
|---|---|---|
| **Een been leeg** | 8 → 5 en ▢ | L3 (Makkelijk voor een kind in het 4de) |
| **Het dak leeg** | ▢ → 3 en 4 | L3 |
| **Alle splitsingen** | 8 = 0 + ▢, 1 + ▢, 2 + ▢ … (een invultabel, bouwsteen B4) | L3 |
| **Drie benen** | 10 → 2, 3 en ▢ | L4 |
| **Tot 100 op twee manieren** | 45 → 40 en ▢ · 45 → 30 en ▢ | L4 |
| **Vriendjes van 100 en 1 000** | 100 → 37 en ▢ · 1 000 → 650 en ▢ | L4 (100), L5 (1 000) |
| **Vriendjes van 1** | 1 → 0,35 en ▢ | L5 (tienden, honderdsten), L6 (ook 3/8 + ▢ = 1) |

**Leerlijn** (in `inhoud/`, zoals elke vaardigheid):
- **L3:** tot 10 en tot 20.
- **L4:** tot 100.
- **L5:** tot 1 000 en tot 1 met kommagetallen.
- **L6:** ook breuken tot 1.
- **Later, met L1–L2:** L1 tot 10 (paraat), L2 tot 20 en tot 100.

## Denkfouten (met wat het programma zegt; ≤ 2 regels, verklapt het antwoord niet)
| Code | Het kind doet | Melding |
|---|---|---|
| `spl_opgeteld` | telt het dak en het been op (8 en 5 → 13) | "Het dak is het grootste getal: de twee benen samen zijn 8. 5 + ▢ = 8." |
| `spl_verschil_dak` | bij een leeg dak het verschil (3 en 4 → 1) | "Het dak is de twee benen samen. Tel ze op." |
| `spl_een_ernaast` | één te veel of te weinig (8 en 5 → 2 of 4) | "Bijna! Tel verder vanaf 5 tot je bij 8 bent." |
| `spl_elk_cijfer` | maakt bij 100 elk cijfer tot 10 (37 → 73) | "37 + 73 = 110. De tientallen gaan tot 9, de eenheden tot 10." |
| `spl_komma` | 0,35 → 0,75 of 0,7 | "Tel na: 0,35 + jouw getal moet precies 1 zijn. Denk aan 35 + ▢ = 100." |

## Tips en leerstof
- **Tip 1:** "Wat staat er al in een been? Hoeveel komt er nog bij tot het dak?"
- **Tip 2:** "Tel verder vanaf het kleine getal tot het dak, of reken: dak − been."
- **Leerstof:**
  - de splitsingen tot 10 als tabel;
  - de vriendjes van 10 (1 + 9, 2 + 8 …);
  - vriendjes van 100: de tientallen tot 9, de eenheden tot 10 (37 + 63);
  - hetzelfde bij 1 000 en bij 1 (0,35 + 0,65).

## Gekozen
- **15/12 (de ontwikkelaar):** dit hoort bij wat later komt, om Leeravontuur uit te breiden naar een groter publiek (Wiskunde
  L1–L2). Nu niet bouwen. De open vragen hieronder blijven tot dan open.

## Open vragen (de ontwikkelaar beslist)
1. **Voor wie?**
   - Voor het testkind (5de) zijn de splitsingen tot 10 te makkelijk; de vriendjes van 100, 1 000 en 1 niet.
   - Voor een jonger kind is het hele L1–L2-stuk nodig, en dat komt na de demo.
   - **Aanbeveling:** nu bouwen vanaf L3 met de leerlijn hierboven; de rijen voor L1–L2 komen er later bij.
2. **De naam in het menu.**
   - Opties: *Splitsbenen*, *Splitshuisjes* of *Splitsen en aanvullen*.
   - Hoofdrekenen heeft al *Slim × en : (splitsen)*, dus alleen "Splitsen" zou verwarren.
   - **Aanbeveling:** *Splitsbenen* (het woord van de klas), met de omschrijving "splitsen en aanvullen tot 10, 100,
     1 000 en 1".
3. **Waar?**
   - In **Getallen** (nu 4 onderwerpen) of in **Hoofdrekenen** (nu 6).
   - **Aanbeveling:** Getallen, als 5de onderwerp. Op.stap zet splitsen bij de getallenkennis. Het telt mee in
     Gemengd.
4. **Snelrekenen** krijgt een soort *Vriendjes van 10 en 100* (60 seconden, zoals de tafels).
   **Aanbeveling:** ja, als tweede stap. Het is klein: één regel in `kern/snelrekenen.py` en `snel=` in het menu.
5. **Wanneer?**
   - Ná de PDCA (modules 4–6) of ervoor.
   - **Aanbeveling:** na de PDCA, als eerste nieuwe onderwerp na 1.0.0. Het is één versie, maar het zou de handleiding
     van de PDCA meteen weer onvolledig maken.

## Fasen (pas als alles gekozen is)
1. **Eén versie: het onderwerp.**
   - Het model `Splitsbeen` in `kern/modellen.py`: dak, benen, één vak leeg.
   - Het onderwerp met leerlijn-JSON, denkfouten, tips en leerstof; `kern/catalogus.py`; de regel in
     `terminal/curriculum/`.
   - Het tekenen in de vraag (`terminal/vraag_object.py`, zoals de klok en de invultabel), met `--ascii`.
   - Tests:
     - kern: elk leerjaar heeft genoeg verschillende vragen; elke denkfout wordt herkend;
     - scherm: met nepscherm, toetsen en een klik op de zone;
     - de aapjestest.
   - tmux 80×24 en 120×40.
   - De id komt in `NOG_TE_BESCHRIJVEN` (of meteen een stukje handleiding, als de PDCA dan al af is).
2. **(Als vraag 4 ja is) Snelrekenen:** *Vriendjes van 10 en 100*.
3. **Later, met Wiskunde L1–L2:** de rijen L1 en L2 in de leerlijn, en een getalbeeld (rekenrek of dobbelsteen) op
   Makkelijk.
