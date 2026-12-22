# Leeravontuur: to-do (stand 10/12/2026, 0.52.0)

De richting en de volgorde staan in [koers.md](koers.md). Nieuwe ideeën: een fout die het kind merkt = meteen; past
in de huidige periode = in de rij; al de rest = hier geparkeerd. De ideeën zelf staan in [werk/](../werk/README.md).

## Voor de ontwikkelaar
- [ ] 0.34.1 testen met `docs/testlijst.md` (op een kopie, `LEERAVONTUUR_DATA`).
- [ ] Issues #24 (logboek, gebouwd in 0.22.0) en #18 (plaatswaarden bij cijferen, gebouwd in 0.21.4) sluiten.
- [ ] De oude branches verwijderen: `beta-inventaris`, `taal-spiekbrief`, `schermen-2-bouwstenen`, `werk-avatar-ouders`
      en `werk-vaardigheidspunten` (hun inhoud staat al op `main` of hieronder) en de branches die al samengevoegd zijn.
- [ ] Beslissen (4/12): in een examen ook het ✔ van stap 1 en de ✔ ✘ in het klad weg? De tip bij Schatten die altijd
      "4 × € 2,95" zegt (0.99.3: nu "Bijvoorbeeld: € 2,95 is ongeveer € 3.", de ontwikkelaar kijkt na); de inhoudsfout a → dam²; de 9 vragen in [werk/overzicht.md](../werk/overzicht.md);
      [werk/structuur.md](../werk/structuur.md) nakijken.

## Volgende bouwstap (pas na akkoord)
- [x] **Wiskunde L3–L6 tegen de demo** (0.46–0.52, af op 9/12; de kaart: [werk/wiskunde/README.md](../werk/wiskunde/README.md)).
- [x] **De rest van Wiskunde** (de ontwikkelaar, 10/12): W8 · 0.53.0 getallenrelaties en de kleine open stukken; W9 · 0.54.0
      de extra's op het rasterveld (#128).
- [ ] **Taal L3–L6 tegen de demo** (de demo schoof 6 maanden op; de ontwikkelaar, 9/12): de kaart
      [werk/taal/README.md](../werk/taal/README.md) is gekozen, T1–T8. De volgorde: [koers.md](koers.md).
- [ ] Opruimen voor pyflakes (een kleine aparte branch): ongebruikte imports, twee f-strings zonder {…}, een
      lusvariabele `random` in een test; de imports van `kern/catalogus.py` met een uitleg laten staan. Daarna kan
      pyflakes in de CI (de ontwikkelaar 23/11: akkoord).

## Geparkeerd: vragen voor later
- [ ] Machten in het klad (`2² = 4`, `10³ = 1000`): pas als het kind machten leert (de ontwikkelaar, 22/11).
- [ ] Dagtaak: ook in schoolweken, in een lichtere vorm (bv. 15 minuten), om de gewoonte te bouwen? Of alleen in de
      vakanties?
- [ ] Begrijpend lezen: wie schrijft de leesteksten? (Claude schrijft, de ouders kijken na; of teksten van school)
- [ ] Vaardigheidspunten (zoals ELO): oefeningen die zich aanpassen, een grappige rang voor het kind, de echte
      punten voor de leerkracht; de basis voor het ontdekkersdagboek. Zie [werk/vaardigheidspunten.md](../werk/vaardigheidspunten.md) (4/12).
- [ ] Avatar Fase D: speciale uiterlijkheden die alleen via Achievements vrijspelen (Achievement Mode staat nog op
      papier; mogelijke basis: punten en vaardigheidspunten) en een eigen avatar of cosmetica voor scholen die hun
      eigen stijl willen. Eerst Achievement Mode en de schoolkeuzes uitwerken; zie [werk/afgewerkt/avatar-aanpassen.md](../werk/afgewerkt/avatar-aanpassen.md).

## Wiskunde v2 (met feedback; niet meer bevroren sinds 7/12/2026)
- [ ] Groep C: ✔ #19 (QoL vermenigvuldigen, 0.41.0), #20c (spiekbrieven, rest), ✔ #17 (staartdeling, 0.42.0–0.43.0)
- [ ] Geparkeerd (`docs/werkwijzen.md`): Ctrl-C, Enter op het resultaat, toets q, Maten volgens de vaste werkwijze,
      lange voetregels, de tip bij "Hoe laat kom je aan?"
- [ ] Handleidingproject (volledige test + handleiding kind, ouder, coach; schermafdrukken tonen nog 0.19)
  - daarbij: de handleiding zegt nog "spiekbrief" (sinds 0.35.1 heet het in het programma Leerstof); de pagina
    `spiekbrieven.md` wordt `leerstof.md`.
- [ ] Hoofdmenu: nog plaats voor 1 keuze (Gemengd oefenen staat onder Herhalen); Examens, Dagtaak, Frans en
      Avontuur komen eraan = eerst samen een oplossing kiezen
