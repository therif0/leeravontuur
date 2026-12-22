# PDCA van 1.2: alles sinds 1.0.0 nagekeken

**Status:** afgewerkt: 1.0.12 en 1.2.0 (de ontwikkelaar, 22/12/2026: "pdca check since 1.0"). **Hoort bij:** mijlpaal 1.2.0,
[verkoopklaar.md](verkoopklaar.md). Dezelfde werkwijze als [afgewerkt/pdca.md](pdca.md).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** klaar; de release 1.2.0 maakt de ontwikkelaar zelf.
- **Wacht op de ontwikkelaar:** de voorstellen onderaan, de test in de Windows-`.exe`, en de release zelf.
- **Bewijs:** `tests/test_pdca_12.py`, de hele suite, de aapjes met nieuwe zaadjes (`LEERAVONTUUR_AAP_BEGIN`).
- **Valkuilen:** een test die onder `&` loopt, negeert Ctrl-C (`test_stopslot` faalt dan).

## Waarom
Sinds 1.0.0 (18/12) kwamen er elf versies bij, elk apart getest maar nooit samen. De aapjestest vond al een fout die in
`main` stond.

## Plan en Do: de inventaris
- [x] **1. De eerste start.** Nieuw: welkom, rol, wachtwoord, kinderen, klaar, *Wat vind je moeilijk?*, instaptoets
  (tmux 80×24, als leraar). Bestaand: gegevens gemaakt met de code van v1.0.0 (3 kinderen, 360 antwoorden, 253 keer
  punten), daarna geopend met de nieuwe versie: elke rij is dezelfde, er is een reservekopie (`leeravontuur-voor-v6.db`),
  en het wachtwoord wordt eerst gevraagd. Terug naar 1.0.0: een duidelijke melding, de databank blijft heel.
- [x] **2. Het kind.** 20 gesimuleerde kinderen, elk 6 weken, door de echte schermen: goed of zwak, stoppen halverwege, het
  venster hard sluiten. Gezien: Voor jou, Eerst herhalen, de korte check, Zo ben je gegroeid, de uitdaging. Geen crash.
  Het rapport telt evenveel antwoorden als de databank, en elke oefendag staat in het gebruikslog.
- [x] **3. F12.** In een vraag, het hoofdmenu en ouder/leraar; Esc en Enter gaan terug naar dezelfde vraag, met wat er al
  getypt was. Zeg het ons.
- [x] **4. Ouder/leraar.** Rapport, Gebruik, Leerjaar en niveau (een voorstel aanpassen, per vak), Opmerkingen met V.
- [x] **5. `--demo`.** Demokind, democlas, weghalen, overslaan; ook op 120×40 en met `--ascii`.
- [x] **6. Onderaan.** Het gebruikslog, mislukte schrijfopdrachten, een kind wissen, de klik op de broodkruimel.
- [x] **De code** van v1.0.0 tot nu één keer gelezen (de schermen, de opslag en de nieuwe kernbestanden).
- [x] **Aapjes** met nieuwe zaadjes: 20 × 3000 stappen in de app, 40 × 3000 vanaf de eerste start en met `--demo`, en 10
  zaadjes gericht in elke oefening.

## Check: gevonden en opgelost (1.0.12)
| Wat | Gevolg |
|---|---|
| Een opmerking die niet bewaard kon worden, kreeg toch "Je melding is bewaard" | verloren werk zonder het te weten |
| "Alles van dit kind wissen" liet zijn opmerkingen staan, met naam en schermbeeld | de melding klopte niet (privacy) |
| Het voorstel voor het leerjaar telde alle niveaus samen | fouten op Heel moeilijk gaven "een jaar lager" |
| Sloot het programma tijdens het laden van de democlas, dan bleven halve demokinderen voorgoed staan | niet meer weg te halen |
| Oude opmerkingen (vóór 1.0.2) bleven "nog te versturen" | elke mail bevatte ze opnieuw |
| F12 bij ouder/leraar stond op naam van het kind dat eerder oefende | verkeerde afzender |
| Een ander leerjaar voor het kind liet de klaargezette niveaus staan | plots een jaar te moeilijk of te makkelijk |
| "instap" in rapport en export; afgebroken regels in het rapport; een afgeknipte regel in Zeg het ons; "een leerling wat het moeilijk vindt" | slordig |

Bij het maken van de schermafdrukken voor 1.2.0 kwam er nog één bij: *Woordenschat* (Taal en Frans) stond twee keer in het
rapport zonder verschil. Opgelost in 1.2.0. De voornaam van het testkind stond nog in de handleiding, de tests en
`docs/plan.md`; nu heet het voorbeeldkind Mila.

Geen enkele fout moest een GitHub-issue worden.

## Voorstellen (de ontwikkelaar beslist)
1. **Waar stuurt een ouder zijn bestand naartoe?** Opmerkingen en gebruikslog zeggen "naar Solve It Now", maar zonder adres
   (dat staat bewust niet in de openbare repo). *Aanbeveling:* geef de testgezinnen het adres zelf, tot het in de
   uitgave mag.
2. **Voor jou telt alle niveaus samen:** wie alles op Makkelijk juist heeft, heet *beheerst*. *Aanbeveling:* zo laten tot er
   echte gegevens van gezinnen zijn, en dan bekijken.
3. **Taal heeft geen echte uitdaging** (nu: Tekst ordenen en verbeteren). *Aanbeveling:* later een taalpuzzel, zoals
   Speurneus bij Wiskunde.

## Act: 1.2.0
- [x] Na de eerste test van de ontwikkelaar (22/12): ★ Voor jou als keuze 2 onder het kopje OEFENEN (gekozen uit twee
  schetsen); *Zeg het ons* uit het menu, F12 als uitleg; F12 met een soort. Zijn vraag of F12 bij *Er klopt iets niet* de
  denkstappen kan tonen: ja, uit de kern (elk onderwerp heeft uitleg: 3000 van 3000 vragen), maar pas na het nakijken, zodat
  niemand er het antwoord mee opzoekt.
- [x] Zijn fout: na de eerste start kwam er geen vraag voor het kind. Nagebootst: het kind was eerder alleen begonnen en
  had de vragen overgeslagen. Opgelost (`onboarding.klaar`, en altijd bij Voor jou).
- [x] De handleiding, de schermafdrukken, de testlijst.
- [x] CHANGELOG, VERSIE, README, koers, de structuurkaart; de werkbestanden naar `afgewerkt/`.
- [x] Het releasescript voor de ontwikkelaar, en het verslag.
