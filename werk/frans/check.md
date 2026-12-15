# F9 · 0.77.0 Frans: check + act

**Status:** gebouwd (0.77.0, therif0/leeravontuur#183; Claude, zelfstandig, 14/12/2026; de vader kijkt na in de PR) · **Branch:** `f9-frans-check`
· **Hoort bij:** [autonoom.md](../autonoom.md), [README.md](README.md)

## Plan: wat de bronbestanden vragen, naast wat er is
| Bron (L5–L6, minimumdoelen Frans) | Gebouwd in | Gat? |
|---|---|---|
| [woordenschat](woordenschat.md) (6-10.6.1–3: woorden, lexicale structuren) | F1 (8 thema's, 379 woorden), F2 (getallen, woordveld, structuren) | – (de vergelijking met Bijlage 1 wacht op de vader: #161) |
| [lidwoorden-naamwoorden](lidwoorden-naamwoorden.md) (6-10.5.1, 6-10.7.2–3, 6-10.7.6) | F2 (lidwoord, deelaanduidend, samentrekking, bijvoeglijk, structuren) | **deels:** de markeerders *schrijven* ja, *aanduiden* niet → #179 (na 0.99.0) |
| [werkwoorden](werkwoorden.md) (6-10.3.6, 6-10.5.1, 6-10.7.4, 6-10.7.6) | F3 (être, avoir, -er, aller, faire, de tabel), F4 (futur proche, passé composé, welke tijd?, omzetten) | – |
| [voornaamwoorden](voornaamwoorden.md) (6-10.7.6) | F5 (onderwerp, beklemtoond, bezittelijk, aanwijzend, vragend, lijdend voorwerp) | – |
| [zinnen-vragen-ontkenning](zinnen-vragen-ontkenning.md) (6-10.3.3–5, 6-10.4.1–6, 6-10.7.6) | F6 (zinnen maken, ne … pas, vragen, antwoorden, verbinden) | – |
| [lezen-vertalen-schrijven](lezen-vertalen-schrijven.md) (6-10.2.x lezen, 6-10.5.x schrijven, 6-10.9.x) | F7 (korte teksten, naar het NL, naar het FR, raad het woord) | **deels:** uit het geheugen schrijven en een tekst aanvullen → #168 (na 0.99.0); luisteren en spreken (6-10.1.x) → #143 (geen geluid) |
| [cultuur](cultuur.md) (6-10.8.1–3) | F8 (cultuur, van buiten leren, door elkaar) | – |

49 onderwerpen in 8 domeinen + Door elkaar; elk domein met plaats heeft Gemengd.

## Check
- **Elk Frans-onderwerp × elk leerjaar × 1000 vragen** (`t11_audit.py frans.`): geen crash, geen juist antwoord dat
  fout telt, **geen vraag met 2 juiste opties**, geen dubbele optie, geen vraag langer dan 108 tekens. Weinig
  verschillende vragen bij de kaartjes (Cultuur, Lezen): zo gekozen, de lijsten zijn vast.
- **Te lang:** 386 uitleggen > 112 tekens, allemaal "Ook goed: …" bij Naar het Frans (tot 8 vormen, sommige alleen
  met een komma anders) → A1.
- **Elk scherm** (automatisch, de echte schermen met het nepscherm): elk onderwerp × 3 niveaus × fout, fout, tweede
  kans, klad; op 80×24, 120×40 en 80×24 ASCII: geen crash, niets breder of hoger dan het scherm, **0 tekens buiten
  ASCII**. Ingekort met "…": alleen de omschrijvingen in de menu's (zo gebouwd); elk ander "…" is een echte "…"
  (*ne … pas*). Zinnen maken op 80×24: het vak "Wat ging er mis?" is te klein voor de hele uitleg, maar de kolom
  zelf toont de juiste volgorde (`toon_juist`): geen gat.
- **Het niveau** heet in de kop "Makkelijk (begin Frans (5de leerjaar))": haakjes in haakjes → A2.
- **ASCII** (#177): œ werd o (*sœur* → *sour*), de hint toonde "e = e'" → A3.
- **Het geslacht over alle lijsten heen:** elk *le/la/un/une/du/au/ce/cette/mon/ma …* + een woord uit de woordenlijst
  (25 lijsten): 0 tegenstrijdigheden (1 vals alarm: *je le porte*).
- **Reviewer-agent** (fris, over alle lijsten en teksten samen): Belgisch Frans, dezelfde woorden voor hetzelfde,
  dezelfde vaktermen. 18 bevindingen (3 moet, 9 beter, 6 klein); elk nagekeken in de lijsten → A4, 4 niet
  overgenomen (zie daar).
- **Oude gegevens** (een kopie): Frans in Herhalen, het rapport en de punten blijven juist.

## Act (wat 0.77.0 verandert)
- **A1 · Ook goed:** hoogstens 2 andere vormen, dan "(en nog N andere)"; een vorm die alleen een komma verschilt,
  telt niet als andere vorm. Alle vormen blijven juist.
- **A2 · Het niveau** heet "begin Frans, 5de leerjaar" (zonder haakjes; de kop zet het al tussen haakjes).
- **A3 · ASCII (#177):** de hint zonder snelcodes (`kern/werkwijze.hint_voor`); œ wordt oe vóór het afbreken
  (`terminal/tekst.leesbaar`), ook in de keuzes en in het tekstje van Van buiten leren. Na /code-review ook in de
  leestekst, de stukken van Zinnen maken, de werkwoordzin, de titel van een tekstje en de menu's; de spiekbrieven
  zonder snelcodes; de hint uit twee stukken (`FRANS_HINT` + `SNELCODES`) in plaats van een split op tekst. Een
  rondgang langs alle Frans-schermen in ASCII (œ tijdelijk als ~) vond nog het overzicht na de reeks, tips, het
  gesprek en een gemarkeerd woord → vangnet in `Scherm.put` (`tekens.oe_uitschrijven`); daarna 0.
- **A4 · Reviewer:** *huistaak/huistaken* en *speeltje(s)* tellen als juist; "Morgen ga ik naar Brussel" mag ook
  met de nabije toekomst (*je vais aller*); *brave* → braaf is een denkfout van de context, geen valse vriend;
  *à La Panne* (Frans) in de tekst over De Panne; *en cinquième primaire*; *mamie*; de Gilles gooien *appelsienen*;
  *een rood kleed*; geen spatie meer vóór "?" (9 zinnen); aller/arriver met être "net als een paar andere", "de
  meeste" met avoir; *la soupe = de soep* bij *je la mange*; na pas wordt ook *de la* → de; de denkfout
  `fr_onbepaald` noemt ook des. **Niet overgenomen:** "de verleden tijd (passé composé)" blijft (een naam naar de
  betekenis, zoals "nu" en "de nabije toekomst"; de tips zeggen al "ik heb gespeeld"); *c'est moi* (komt in geen
  oefening voor); de elisie-tips (zeggen al "voor een klinker"); *t-shirt* (zo schrijft het Frans het, T-shirt in
  het Nederlands).
- **A5 · œ typen (de vader, 14/12):** typ oe, en in een woord met œ (sœur, cœur, œuf …) wordt het vanzelf œ
  (`accenten.oe_woord`, na elke toets via `snelcode`); niet in ASCII.
- **A6 · Merci (de zoon testte, 14/12):** *dank u* was al juist; nu ook *dankjewel/dankuwel*. *dankje* en *danku* aan
  elkaar = denkfout `fr_nl_los` ("Bijna!", tweede kans). De vader kijkt in de antwoordenlijst wat er echt getypt werd.
- **Issues:** #179 (markeerders aanduiden, nooit aangemaakt in F2).

## Fasen
- [x] 1. Check (audit, schermen, geslacht) · [x] 2. Reviewer verwerken · [ ] 3. Bewijs (suite, aapjes, tmux,
  oude gegevens, /code-review) · [ ] 4. Documenten, PR, samenvoegen, #141
