# De koers: waar we naartoe gaan

Eén pagina om altijd in de juiste richting te werken. De details staan in [plan.md](plan.md), wat er nu openstaat in
[todo.md](todo.md). De ontwikkelaar beslist; deze pagina wordt bijgestuurd op het einde van elke periode.

## Het doel
**Twee doelen, even zwaar, om beurten** (tot de demo gaat het product voor, de ontwikkelaar 8/12):
- 🧒 **het testkind:** wat hij dit schooljaar nodig heeft, en dat hij niet vergeet wat hij al kan;
- 🌍 **het product:** een leerprogramma dat ook andere Vlaamse kinderen, scholen en coaches kunnen gebruiken (Taal,
  Frans, coach, licenties: `werk/licentie.md`).

Elke periode hieronder dient vooral één van de twee. Zo krijgt elk doel zijn beurt.

**Niet vergeten.** Wat een kind niet traint, vergeet het. Daarom is **gemengd oefenen** de basis van wat komt:
korte reeksen met vragen uit alle (of gekozen) onderwerpen, met meer gewicht voor wat lang niet geoefend werd.

## De vaste datum
**De demo in een school** die interesse heeft (de ontwikkelaar stelt voor vanaf zijn laptop). Eerst 15 februari 2027;
**op 9/12 schoof ze 6 maanden op** (rond half augustus 2027, de dag kiest de ontwikkelaar). Twee weken vóór de demo moet
alles werken en stabiel zijn, daarna niets nieuws meer, alleen fouten. De extra tijd gaat naar **Taal L3–L6**, op ons
eigen tempo (de ontwikkelaar, 9/12).
De datums van het testkind (examens vóór juni, dagtaak, schooljaarwissel op 1/9/2027) vallen voorlopig weg (8/12). Op
1 september 2027 breekt er niets: de ouder zet het leerjaar van het testkind met de hand op het 6de.

## De periodes
| Periode | Voor | Wat |
|---|---|---|
| tot november 2026 | 🧒 | ✔ 0.23.2 het slot op Stoppen → ✔ 0.24.0 Gemengd oefenen → wiskunde bevroren (tot 7/12/2026) |
| 7/11 → 8/12/2026 | 🧒 🌍 | ✔ Taal: zinsontleding (0.25), werkwoordspelling (0.26) · ✔ schermen 1.0 (0.27–0.40) · ✔ de audit (0.43) · ✔ het scherm Venster, de datum met kalender (0.44–0.45) |
| 9/12/2026 | 🌍 | ✔ **Wiskunde L3–L6** volgens de kaart [werk/wiskunde/README.md](../werk/wiskunde/README.md) (0.46–0.52) · ✔ **de rest van Wiskunde** (W8 · 0.53.0 getallenrelaties en kleine open stukken, W9 · 0.54.0 de extra's op het rasterveld) |
| **9/12/2026 → de demo** | 🌍 | ✔ **Taal L3–L6** volgens de kaart [werk/taal/README.md](../werk/taal/README.md): T1 Woordsoorten en Alle tijden → T2–T3 Spelling → T4 Tekens en leenwoorden → T5–T6 Woordenschat → T7 Zinsontleding+ → T8–T9 Begrijpend lezen → T10 nakijkbaar schrijven → T11 check; ✔ **daarna Frans L5–L6** (F1–F9, de ontwikkelaar 12/12: Claude werkt Taal en Frans zelfstandig af, [werk/afgewerkt/autonoom.md](../werk/afgewerkt/autonoom.md)) · **de laatste 2 weken bevroren**: testen, generale repetitie (geen demo-gegevens) |
| 18/12/2026 | 🧒 🌍 | ✔ **1.0.0**: Wiskunde en Taal L3–L6, Frans L5–L6, nagekeken (de PDCA, 0.99.1–0.99.7), Ouder/leraar (0.99.15). Daarna **1.1.0**: #194 hervatten, #158, #161, de handleiding van Getallenkennis, #213 |
| 22/12/2026 | 🌍 | ✔ **1.2.0** (klaar om te delen): de eerste start, Voor jou, de instaptoets en de korte check, voorstellen voor het niveau, het gebruikslog, opmerkingen via ouder/leraar, `--demo`; nagekeken met een PDCA ([werk/afgewerkt/pdca-1.2.md](../werk/afgewerkt/pdca-1.2.md)). Nog open in **1.1.0**: #158 en #161 · **januari 2027**: Frans aanvullen (#226) |
| 22/12/2026 | 🧒 🌍 | ✔ **1.3.0**: verdergaan in dezelfde vraag, de pot en de bonus in één keer ([werk/afgewerkt/hervatten.md](../werk/afgewerkt/hervatten.md)). ✔ **1.3.1**: tien nieuwe leesteksten voor het 5de, zelf kiezen ([werk/afgewerkt/taal/leesteksten.md](../werk/afgewerkt/taal/leesteksten.md)). ✔ **1.4.0**: regelmaat (dagdoel en week) · **vanaf 1.4.3 tot hoogstens 1.99** werkt Claude zelfstandig de rij in [werk/zelfstandig.md](../werk/zelfstandig.md) af |
| ± augustus 2027 | 🌍 | **de demo** (6 maanden later dan gepland; de ontwikkelaar, 9/12) |
| na de demo | 🌍 | **Wiskunde L1–L2** (1ste graad; de 2de graad L3–L4 is er al): `L1` en `L2` in `kern/leerjaren.py`, elke leerlijn L1–L2 of "pas vanaf" |
| daarna | 🌍 | **Leerlingen:** vaardigheidspunten, rapporten voor de leerkracht, het niveau per leerling, een wachtwoord per leerling |
| daarna | 🌍 | **Servermodus** (een eigen werkbestand): het programma op één server, leerlingen loggen in via SSH (PuTTY) of een webterminal |
| daarna | 🌍 | **Beveiliging voor scholen** (zodra hun eisen er zijn), met de licentie |
| geparkeerd | 🧒 | examens, rekenpuzzels, dagtaak/vakantiewerk, schooljaarwissel en leerlijnen tot 2de middelbaar, coach, handleidingproject, publicatie |
| niet gepland | 🌍 | alles met geluid: dictee, luisteren, spreken en Taal L1–L2 (klanken, technisch lezen). Dat vraagt opnames met een goede microfoon en een uitstekende stem; alleen als er vraag naar is (de ontwikkelaar, 25/12; #142, #143) |

## De bouwstenen (waarom deze volgorde)
**Eerst wat overal terugkomt, dan de onderwerpen.** De 42 wiskundebestanden overlappen sterk; daarom komen eerst
de gedeelde bouwstenen (een gewone keuzevraag, een ordenlijst, ≤ en ≥, een invultabel, een rasterveld, weergaven
voor grafieken en figuren), daarna de clusters die erop steunen. Het rasterveld en de weergaven komen het laatst:
die zijn het grootst, en wat erop steunt (Ruimtefiguren, een staafdiagram maken) staat bovenaan de snijlijn als het
krap wordt. Elk onderwerp gebruikt de bestaande machine: `Onderwerp.maak(jaar)`, `kern/catalogus.py`, één
Oefenaar, de vaste werkwijze.

## De regel voor nieuwe ideeën
1. **Een fout die het kind merkt** → meteen (een eigen branch en PR).
2. **Past in de huidige periode** → in de rij.
3. **Al de rest** → geparkeerd in [todo.md](todo.md).

Op het einde van elke periode kijken we samen naar deze pagina en de parkeerlijst, en sturen we bij.
