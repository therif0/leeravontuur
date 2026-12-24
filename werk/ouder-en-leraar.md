# Ouder en leraar: elk een eigen rapport

**Status:** voorstel, wacht op de keuzes van de ontwikkelaar (24/12/2026). Er wordt nog niets gebouwd.

## Waarom
De ontwikkelaar (24/12), bij de regel *juist zonder voorbeeld*: "Hier begint de splitsing tussen ouder en leraar." Tot nu ziet iedereen achter het
wachtwoord hetzelfde rapport. Een ouder wil weten *gaat het goed en waarmee help ik?* Een leraar wil weten *wat beheerst dit kind precies?*

## Wat er al is
- Bij de eerste start kiest de volwassene **ouder** of **leraar** (`kern/onboarding.py`, `rol`). Dat verandert nu alleen woorden (*je kinderen* of
  *je leerlingen*).
- Er is één wachtwoord en één deel *Ouder/leraar*.
- Sinds 1.39.0 bewaart elk antwoord in *Slim × en :* de soort vraag, de stap van de leerstof, en of het kind spiekte. Er gaat dus niets verloren terwijl
  dit voorstel wacht.

## Voorstel: wie ziet wat?

| | Ouder | Leraar |
|---|---|---|
| Wat ging goed, hoe lang geoefend, laatste fouten | ja | ja |
| *juist zonder voorbeeld: 14 van 20* | ja, 1 regel per onderwerp | ja, en per soort vraag |
| De stap van de leerstof per soort (open … dicht) en hoe vaak er gespiekt werd | nee | ja |
| De vaardigheidspunten | nee | ja (zoals beslist in [vaardigheidspunten.md](vaardigheidspunten.md)) |
| Leerstof altijd open laten | ja | ja |

Het is **hetzelfde rapport met meer of minder**, geen 2 rapporten: de kern berekent alles één keer, en de rol kiest wat er staat.

## Vragen voor de ontwikkelaar
1. **Kiest de rol van de eerste start wat er in het rapport staat?** Aanbeveling: ja, en ze is te wijzigen in het deel Ouder/leraar. Een kind heeft dan één
   soort volwassene per computer.
2. **Mag een ouder "meer details" openen?** Aanbeveling: nee. De punten zijn een meting, en thuis worden ze snel een cijfer. (Zo besliste de ontwikkelaar
   het al voor de vaardigheidspunten.)
3. **Een eigen wachtwoord per rol?** Aanbeveling: nu niet. Dat is pas nodig als een ouder en een leraar dezelfde computer gebruiken.
4. **Wanneer?** Aanbeveling: na de week met fase 2 van [leerstof.md](leerstof.md). Dan zijn er echte gegevens om te tonen.
