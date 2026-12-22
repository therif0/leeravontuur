# Issues opruimen (7/12/2026)

**Status:** afgewerkt: gebouwd in 0.40.1–0.45.0. Alleen #95 (een kader rond de andere schermen) is niet gebouwd: dat blijft een
open GitHub-issue.

**Hervatten:** lees de regel **Nu**; elke fase op een eigen branch met een pull request (zie CLAUDE.md).

**Nu:** I1 (0.40.1), I2 (0.41.0, #19), #17 (0.42.0–0.43.0, `werk/afgewerkt/wiskunde/staartdeling.md`) en de audit
(0.43.1–0.43.3, `werk/afgewerkt/consistentie.md`) zijn samengevoegd; #85–#88, #17 en #19 gesloten. Ook #102 (0.44.1)
en #105 (0.45.0) zijn gesloten. Wacht op de ontwikkelaar: de schets voor #95 (in het issue). Dit bestand verhuisde op 22/12 naar
`werk/afgewerkt/`.

## De open issues
| Issue | Wat | Oplossing | Kind merkt | Werk |
|---|---|---|---|---|
| #87 | `getallen.py:153` (Afronden, `onderwerp_van_sleutel`): `int(delen[1])` crasht op een sleutel zonder getal | een ongeldige sleutel geeft `None`; dezelfde controle in de 9 andere `onderwerp_van_sleutel`; één test over alle onderwerpen met rare sleutels | nee (een crash minder) | klein |
| #86 | de hint in Vraag valt weg na 2 regels (honderdveld: "r = hele rij"; klok: "Backspace = terug") | `oefenscherm.py:236` kapt de hint af op 2 regels (`:693` op 3): alle stukken tonen; is er te weinig plaats, dan eerst de lege rij onder het object weg, dan Tip korter (minstens 3 rijen). Een test: elk deel van elke hint staat in beeld op 80×24 | ja: de hele hint | klein |
| #85 | Herhalen en Fouten opnieuw tonen in de rand van Vraag niet het onderwerp van de vraag | `Oefenaar.herhalen` en `na_reeks` geven `soorten` per vraag door, zoals `speel_plan` (`oefenaar.py:415`): "thema · onderwerp" | ja: het onderwerp in de rand | klein |
| #88 | "punten +70" (sterpunten) of het aantal juist bovenaan? | alleen een beslissing: **aanbeveling zo laten** (echte punten; de vinkjes tonen het aantal juist), dan sluiten | nee | geen |
| #95 | een kader rond ouderdeel, kinderkeuze, winkel, slot, oeps, opmerkingen | eerst een schets in een eigen werkbestand (de ontwikkelaar beslist hoe het eruitziet); **aanbeveling: na de audit**, want E2 maakt de vakken herbruikbaar | ja | groot |
| #19 | Cijferen × (Makkelijk/Normaal): vanaf rij 2 vanzelf een plaats opschuiven, een hint, het onthouden nakijken | zie vraag 2 | ja | middel |
| #17 | Staartdeling: de stappen zijn te duidelijk (behalve Makkelijk); zelf navigeren | zie vraag 2: eerst een schets | ja | groot |

## Fasen (na "actie")
- [x] **I1 · 0.40.1 — Drie kleine fouten** (#87, #86, #85): één branch, een test per issue, beelden vergeleken (alleen
  de hint en de rand mogen verschillen, en die verschillen worden opgesomd in de PR), tmux 80×24. Sluit #87, #86, #85.
  Afwijking: bij de Schatkaart van het 1ste middelbaar (assenstelsel 11×11) past de laatste hintregel niet op 80×24.
- [x] **#88:** gesloten met het antwoord van de ontwikkelaar.
- [x] **I2 · 0.41.0 — Cijferen ×** (#19): Makkelijk = rij 2 schuift vanzelf op (de 0 staat er al), de aanpak onder het
  rooster, de onthouden-rij nagekeken als je naar de uitkomst gaat of Enter duwt (fout = rood + "! Redeneringsfout");
  Makkelijk en Normaal = F1 zegt het als een afgewerkte rij niet klopt. Moeilijk en hoger: niets.
- [x] **#17:** gebouwd in 0.42.0 en 0.43.0 (`werk/afgewerkt/wiskunde/staartdeling.md`); gesloten.

## Beslist (de ontwikkelaar, 7/12)
1. **#88:** zo laten, en sluiten.
2. **#19 en #17 (Cijferen):** `docs/koers.md` zegt "wiskunde bevroren, alleen nog fouten die het kind merkt". Dit zijn
   verbeteringen, geen fouten. **Beslist:** #19 nu (het is duidelijk beschreven: Makkelijk = vanzelf opschuiven +
   de hint + het onthouden in het rood nakijken voor het antwoord; Normaal = nakijken als hij F1 duwt; hoger = niets);
   voor #17 eerst een schets in een werkbestand (hoe navigeert het kind zelf, en wat zie je per niveau).
3. **#95:** na de audit, met een schets.
