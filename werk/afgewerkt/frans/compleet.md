# 0.99.0 Frans compleet

**Status:** afgewerkt: gebouwd in 0.99.0 (therif0/leeravontuur#184). Wat daarna geparkeerd werd, staat onderaan. ·
**Hoort bij:** [autonoom.md](../autonoom.md), [README.md](README.md), mijlpaal 1 "Frans F2–F9 compleet"

## Hervatten
- **Nu:** afgewerkt (stappen 1–3 en 5; #176 naar de PDCA). Volgende: de PDCA ([autonoom.md](../autonoom.md)).
- **Code-review (medium):** 3 echte fouten opgelost: twee foute keuzes met dezelfde betekenis (alsjeblieft én
  alstublieft), "alstublieft is s'il te plaît" in de uitleg van een fout, de tekst van cu_honderd (ook 90/900);
  2 kleine: *nonante* (bijna gelijk aan *nonante-neuf*) werd *le chicon*, de uitleg van *Milou* herhaalt Hergé niet.

## Wat en waarom
Geen nieuwe functies: wat het kind merkt of wat open staat in mijlpaal 1, afwerken. Daarna de PDCA naar 1.0.0.

1. **Geen herhaling meer (#182, de ontwikkelaar 14/12: "te veel repetitie").** Op "begin Frans" (leerjaar 4, het niveau
   van het testkind) hadden 12 onderwerpen minder dan 12 kaartjes; Cultuur › Waar spreekt men Frans? maar 3. Een reeks
   is 10 vragen, dus kwam hetzelfde kaartje snel terug.
   - 86 nieuwe kaartjes: Cultuur 42 (Belgisch eerst: Rijsel, Duinkerke, *à tantôt*, *une praline*, *le déjeuner*,
     *le chicon*; wat de Fransen anders zeggen in de uitleg), en 44 op "begin Frans" in Antwoorden, Vragen, Ontkennen,
     Zinnen maken, Naar het Frans, Naar het Nederlands, Raad het woord, Moi/toi, Il/elle.
   - Twee onafhankelijke reviewers; al hun opmerkingen verwerkt (o.a. dubbele ids, een denkfout die niet paste,
     *huitante* weg want bijna gelijk aan *quatre-vingts*).
   - Bewaking: `tests/test_099_frans.py`: elk Frans onderwerp met kaartjes heeft ≥ 12 kaartjes op elk niveau (≥ 10
     zonder accenten) en 10 vragen na elkaar op "begin Frans" zijn allemaal anders.
2. **Jij en u (#181):** een kaartje *s'il vous plaît* = alstublieft; bij *s'il te plaît* blijft "alstublieft" juist,
   met een korte opmerking (tegen jij: alsjeblieft; tegen u: alstublieft).
3. **Winkel (#175):** de naamkolom breder, zodat geen naam meer wordt afgekapt.
4. **Structuurkaart (#176):** verschoven naar de PDCA (de kaart is een momentopname; in de PDCA wordt elke module
   nagekeken, dan meteen ook de kaart).
5. **Samenvatting:** VERSIE 0.99.0, CHANGELOG (Taal en Frans in gewone taal), README; mijlpaal 1 sluiten.

**Na 0.99.0 (geparkeerd, met akkoord van de ontwikkelaar):** #179 (markeerders aanduiden), #168 (uit het geheugen
schrijven, tekst aanvullen, luisteren), #180 (Frans in het Frans, na de PDCA).
