# Gemengd onderaan elk domein van Wiskunde

**Status:** afgewerkt: gebouwd in 0.99.8 (therif0/leeravontuur#200).

## Waarom
Het kind (15/12): "Waarom kan ik bij Cijferen niet gemengd kiezen? Het is of som, verschil, vermenigvuldigen of
staartdelen." Taal en Frans hebben een **Gemengd** onderaan elk domein; Wiskunde niet (alleen via Herhalen › Gemengd
oefenen, met het thema Cijferen aangevinkt).

## De keuze van de ontwikkelaar (15/12)
- Gemengd onderaan **elk** domein van Wiskunde, niet alleen Cijferen.

## Hoe (kleine keuzes van Claude)
- Eén helper voor de drie vakken: `curriculum.gemengd_onderwerp` (Taal en Frans gebruiken ze nu ook; ids en teksten
  blijven gelijk). Uitleg: "alles van <domein> door elkaar". Dezelfde reeks als Taal › Spelling › Gemengd: 10
  vragen, alleen wat het kind al oefende.
- Hoofdrekenen had al een "Gemengd" (snelrekenen, `wiskunde.hoofdrekenen.gemengd`): dat heet nu **Snel gemengd**
  (de id blijft). Het nieuwe Gemengd staat eronder, met de id `wiskunde.hoofdrekenen.door_elkaar`; Verder komt er via
  `menu` op terug ("hoofdrekenen gemengd · 10 vragen").
- Meten heeft nu 10 items (het maximum); "Maten gemengd" (alleen eenheden omzetten) blijft zo heten.
- In het rapport heette die regel na de nieuwe naam "Snel gemengd, snelrekenen" (dubbel). Nu: "Snel gemengd" (een
  label met "snel" erin krijgt geen ", snelrekenen" meer); "Tafels, snelrekenen" blijft.
