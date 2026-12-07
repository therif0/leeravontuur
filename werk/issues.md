# Issues opruimen (7/12/2026)

**Status:** in overleg: wacht op de keuzes van de vader en "actie". Vraag van de vader: "zoveel mogelijk issues
oplossen, met een efficiënte oplossing voor elk". Komt vóór de audit (`werk/consistentie.md`): die wordt dan
0.40.2–0.40.4.

## De open issues
| Issue | Wat | Oplossing | Kind merkt | Werk |
|---|---|---|---|---|
| #87 | `getallen.py:153` (Afronden, `onderwerp_van_sleutel`): `int(delen[1])` crasht op een sleutel zonder getal | een ongeldige sleutel geeft `None`; dezelfde controle in de 9 andere `onderwerp_van_sleutel`; één test over alle onderwerpen met rare sleutels | nee (een crash minder) | klein |
| #86 | de hint in Vraag valt weg na 2 regels (honderdveld: "r = hele rij"; klok: "Backspace = terug") | `oefenscherm.py:236` kapt de hint af op 2 regels (`:693` op 3): alle stukken tonen; is er te weinig plaats, dan eerst de lege rij onder het object weg, dan Tip korter (minstens 3 rijen). Een test: elk deel van elke hint staat in beeld op 80×24 | ja: de hele hint | klein |
| #85 | Herhalen en Fouten opnieuw tonen in de rand van Vraag niet het onderwerp van de vraag | `Oefenaar.herhalen` en `na_reeks` geven `soorten` per vraag door, zoals `speel_plan` (`oefenaar.py:415`): "thema · onderwerp" | ja: het onderwerp in de rand | klein |
| #88 | "punten +70" (sterpunten) of het aantal juist bovenaan? | alleen een beslissing: **aanbeveling zo laten** (echte punten; de vinkjes tonen het aantal juist), dan sluiten | nee | geen |
| #95 | een kader rond ouderdeel, kinderkeuze, winkel, slot, oeps, opmerkingen | eerst een schets in een eigen werkbestand (de vader beslist hoe het eruitziet); **aanbeveling: na de audit**, want E2 maakt de vakken herbruikbaar | ja | groot |
| #19 | Cijferen × (Makkelijk/Normaal): vanaf rij 2 vanzelf een plaats opschuiven, een hint, het onthouden nakijken | zie vraag 2 | ja | middel |
| #17 | Staartdeling: de stappen zijn te duidelijk (behalve Makkelijk); zelf navigeren | zie vraag 2: eerst een schets | ja | groot |

## Fasen (na "actie")
- **I1 · 0.40.1 — Drie kleine fouten** (#87, #86, #85): één branch, een test per issue, beelden vergeleken (alleen de
  hint en de rand mogen verschillen, en die verschillen worden opgesomd in de PR), tmux 80×24. Sluit #87, #86, #85.
- **#88:** sluiten met jouw antwoord.
- **I2 · 0.41.0 — Cijferen** (#19, en #17 als je de schets goedkeurt): alleen als je dat nu wil (vraag 2).

## Te beslissen (de vader)
1. **#88:** zo laten? **Aanbeveling:** ja, en sluiten.
2. **#19 en #17 (Cijferen):** `docs/koers.md` zegt "wiskunde bevroren, alleen nog fouten die het kind merkt". Dit zijn
   verbeteringen, geen fouten. **Aanbeveling:** #19 nu (het is duidelijk beschreven: Makkelijk = vanzelf opschuiven +
   de hint + het onthouden in het rood nakijken voor het antwoord; Normaal = nakijken als hij F1 duwt; hoger = niets);
   voor #17 eerst een schets in een werkbestand (hoe navigeert het kind zelf, en wat zie je per niveau).
3. **#95:** na de audit, met een schets? **Aanbeveling:** ja.
