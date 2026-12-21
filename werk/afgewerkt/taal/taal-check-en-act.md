# T11 · 0.65.0 Taal: check + act

**Status:** afgewerkt: gebouwd in T11 · 0.65.0 (therif0/leeravontuur#160). Het geparkeerde stuk staat in
therif0/leeravontuur#157. · **Hoort bij:** [autonoom.md](../autonoom.md), [README.md](../../taal/README.md)

## Plan: wat de bronbestanden vragen, naast wat er is
| Bron (L3–L6, na te kijken zonder geluid) | Gebouwd in | Gat? |
|---|---|---|
| woordsoorten | T1 Woordsoorten aanduiden | – |
| werkwoordspelling (L6: "alle tijden, ook de **toekomende** tijd") | 0.26 + T1 Alle tijden (ott, ovt, vtt, vvt) | **ja: de ottt ontbreekt** → G1 |
| meervoud, verkleinwoord, lettergreep, eindletters, ei/au, doffe klank | T2, T3 | – |
| hoofdletters-leestekens, apostrof-trema-koppelteken, leenwoorden | T4 | – |
| betekenisrelaties (L5: "hulpbron: het **woordenboek**") | T5 Synoniemen en tegenstellingen | **ja: het woordenboek** → G2 |
| klanken-alfabet (L3: "woorden **alfabetisch ordenen**", aanbeveling: ook op Makkelijk in L4) | – (stond bij "niet nu" samen met L1–L2) | **ja** → G2 |
| samenstellingen-afleidingen, figuurlijk taalgebruik, taalgebruik | T5, T6 | – |
| zinsontleding | 0.25 + T7 | – |
| begrijpend lezen, tekstsoorten, literatuur | T8, T9 | – |
| zinnen-en-teksten-schrijven (het nakijkbare deel) | T10 | – |
| docs/taal.md "later": scheidbare werkwoorden, bijvoeglijk gebruikt voltooid deelwoord, de tekstoefening | – | een keuze van de ontwikkelaar ("later") → **geparkeerd als issue** met een voorstel |

## Check (gedaan vóór het bouwen)
- **Elk Taal-onderwerp × elk leerjaar × 300 vragen** (`t11_audit.py`, 27 onderwerpen): geen crash, geen juist antwoord
  dat fout telt, **geen vraag met 2 juiste opties**, geen dubbele optie, geen vraag langer dan 108 tekens.
- Foute opties zonder denkfout: alleen waar er geen denkfout is (een woord met een andere betekenis, een andere soort
  zin zonder verwarring): dan toont het kaartje zijn uitleg. Zo gekozen in T5–T10; blijft.
- Weinig variatie in L3 bij lijsten met kaartjes (12 kaartjes in Leenwoorden, Zinnen verbinden, Tekst ordenen): L3 is
  alleen Makkelijk voor een kind van het 4de; → een issue (de lijsten aanvullen in de PDCA).
- Open Taal-issues: alleen #155 (in 0.64.1).

## Act (wat 0.65.0 bouwt)
- **G1 · De toekomende tijd (ottt) in Alle tijden** (6de en Heel moeilijk): *Noor zal in het park fietsen.* Welke tijd?
  (altijd 4 keuzes: de juiste en 3 van de 4 andere, in de volgorde ott, ovt, vtt, vvt, ottt; de keuze heet "ottt
  (toekomende tijd)", zonder "later", want *Morgen fietst Noor* is ott) en "zet in de ottt" (zal/zult/zullen + het hele
  werkwoord; bij jij mag zal en zult). Denkfouten: `ws_toekomend` (de tijd niet herkend), `ws_ottt_inf` (*zal
  fietst*), `ws_ottt_zal` (*wij zal*), `ws_niet_toekomend` (zal geschreven, een andere tijd gevraagd). De voorbeelden
  van de spiekbrief gebruiken *puzzelen*: dat werkwoord komt in geen enkele vraag (de reviewer).
- **Herstel (verkeerd nakijken, uit T1):** bij een werkwoord dat hebben én zijn kan krijgen (`hulp_beide`: reizen,
  klimmen …) telde "zet in de vtt" alleen het ene goed. Nu mogen allebei; *rijden* (door de stad) kreeg `hulp_beide`.
- **G2 · Nieuw onderwerp "Alfabet en woordenboek"** (`taal.woordenschat.woordenboek`, in Woordenschat, vóór Gemengd):
  - *Alfabetisch ordenen* (de ordenlijst in een kolom): 4 woorden; L3 een andere of dezelfde eerste letter, L4 2 gelijke
    letters, L5–L6 3 gelijke letters. Denkfout `wb_volgende_letter`.
  - *Tussen welke twee trefwoorden staat het woord?* (meerkeuze met 4 paren op alfabet; het woord heeft altijd een
    trefwoord vóór en na zich).
  - *Welk woord zoek je op?* (het trefwoord: *liep* → lopen, *katten* → kat, *huisjes* → huis, *mooiste* → mooi;
    L4 meervoud en verkleinwoord, L5 + werkwoorden, L6 + trappen van vergelijking). Denkfouten `wb_meervoud`,
    `wb_verkleinwoord`, `wb_werkwoord`, `wb_trap` (de vorm uit de zin gekozen), `wb_andere_vorm` (een andere vorm).
  - Een nieuwe lijst `inhoud/taal/woordenschat/woordenboek.json`: 23 groepen woorden met dezelfde eerste letters
    (alleen a–z, geen ij of y: sommige woordenboeken zetten ij bij de y) en 40 kaartjes "welk woord zoek je op?".
    Nagekeken door een reviewer-agent: 8 MUST (o.a. *koekje* en *kopje* zijn zelf een trefwoord, een voorbeeld op de
    spiekbrief dat een vraag verklapte) en de NICE (*bom* → *bol*, *brommer* → *bromfiets*, *blaren* …), alles
    verwerkt.
- **Issues:** het geparkeerde stuk (scheidbare werkwoorden, bijvoeglijk vd, tekstoefening) en de L3-lijsten.
- `python3 docs/tools/handleiding.py`, de tabellen per leerjaar; `NOG_TE_BESCHRIJVEN` + het nieuwe onderwerp.

## Check na het bouwen
Gedaan (zie de pull request): suite, lange aapjestest, Gemengd, tmux 80×24 en 120×40 (toetsen en muis, ASCII), een
vergelijking met oude gegevens (een kopie: Herhalen, rapport en punten van Taal blijven juist), een reviewer-agent op
alle teksten voor het kind van G1 en G2 én een frisse blik op de woorden in de Leerstof van heel Taal (dezelfde
woorden voor hetzelfde), `/code-review`.
