# Naar 1.0.0: wat nog moet

**Status:** gebouwd: 0.99.15 (PR #212), 0.99.16 (PR #214) en 1.0.0 (de ontwikkelaar: "actie", 18/12/2026). Open: de tag en
de release van 1.0.0 (het PowerShell-script van de ontwikkelaar). Vervangt het "Voorstel
1.0.0" onderaan [pdca.md](pdca.md).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** niets meer; daarna 1.1.0 (zie onderaan).
- **Wacht op de ontwikkelaar:** de tag en de release van 1.0.0 (zijn PowerShell-script).
- **Bewijs per versie:** volledige suite, aapjestest, tmux 80×24, `python3 docs/tools/handleiding.py --controleer`.
- **Valkuilen:** na het bouwen de status van dit bestand bijwerken en het verhuizen (regel van 16/12); 1.0.0 brengt
  niets nieuws.

## Waar we staan
- ✔ Wiskunde W1–W9 (0.46–0.54), Taal T1–T11 (0.55–0.65), Frans F1–F9 en Frans compleet (0.66–0.99.0).
- ✔ De PDCA: elke module nagekeken, de handleiding herschreven (0.99.1–0.99.7).
- ✔ Daarna: Gemengd in Wiskunde (0.99.8), Frans in het Frans (0.99.9–0.99.14), Getallenkennis (0.99.12).
- ✔ De structuurkaart tot 0.99.14, `werk/` opgeruimd, de tags en releases v0.99.1–v0.99.14.
- Mijlpaal 1.0.0: geen open issues.

## Gekozen (de ontwikkelaar, 18/12)
- Zijn manuele controle (testlijst): niets gevonden. Het testkind probeerde al veel modules: alles werkt.
- Vóór 1.0: alleen #199 (dode code en dubbels weg). #158 (de lijsten van L3), #161 (Bijlage 1) en de handleiding van
  Getallenkennis gaan naar 1.1.0.
- #145: de 3 keuzes van W9 blijven zoals gebouwd (issue gesloten).
- **Ook vóór 1.0 (de ontwikkelaar, 18/12, "actie"):**
  - *Een kind kan het ouderwachtwoord te makkelijk wissen*: het aanmeldscherm toont zelf het commando
    `--wachtwoord-vergeten`, en `JA` volstaat. Gekozen (de ontwikkelaar, 18/12): **ontgrendelen via Solve It Now**
    (vraag en antwoord):
    - `--wachtwoord-vergeten` toont een unieke vraagcode (bv. `HV-7KQ2M-X4PLA-93F`), willekeurig, bewaard in de opslag
      (`algemeen`, geen migratie): wie het commando opnieuw start, ziet dezelfde code.
    - De klant stuurt die code naar Solve It Now. De ontwikkelaar maakt met zijn eigen programma (`tools/licentie_maken.py
      --ontgrendel <vraagcode>`, met zijn geheime sleutel die alleen bij hem staat) een ontgrendelcode: een
      Ed25519-handtekening over de vraagcode (`HO1-…`, ± 100 tekens, om te plakken).
    - Het programma kijkt de ontgrendelcode na met de **publieke** sleutel in de code (`kern/herstel.py`, niet te
      veranderen met een omgevingsvariabele). Klopt ze: het wachtwoord en de vraagcode worden gewist (eenmalig, een
      oude ontgrendelcode werkt nooit meer). `JA` werkt niet meer.
    - Het aanmeldscherm toont het commando niet meer, alleen: vraag hulp aan Solve It Now.
    - Het sleutelpaar: hetzelfde als voor de licenties (één geheim bestand om te bewaren; de handtekening is gescheiden
      door een eigen voorvoegsel). De ontwikkelaar maakt het met `--nieuw` op zijn computer en geeft alleen de publieke
      sleutel. Het wachtwoord kiezen bij de allereerste start: blijft zoals nu.
  - *"Ouder" heet tijdelijk "Ouder/leraar"* (tot er een module voor leraren is): overal waar het zichtbaar is (menu,
    titel, wachtwoord, pincode, teksten voor het kind, handleiding, testlijst). Bewaarde ids en startargumenten
    (`--ouder`) blijven.

## Fasen (na "actie")
| Versie | Wat |
|---|---|
| 0.99.15 | Ouder/leraar: ontgrendelen via Solve It Now en de nieuwe naam. Bewijs: suite, aapjestest, tmux 80×24 (aanmelden, `--wachtwoord-vergeten` met een echte en een valse code), nieuwe tests. Samenvoegen pas met de publieke sleutel van de ontwikkelaar. |
| 0.99.16 | #199: `selectie.kies()` weg, `_plaats(n, k)` zonder `n`, `stel_samen` zonder `zin_keuze`, de dubbels `PLAATSEN` en `_decimalen` samen (alleen als het gedrag gelijk blijft). Bewijs: suite, aapjestest, structuurkaart. |
| 1.0.0 | geen nieuwe functies: `VERSIE`, in de CHANGELOG "1.0.0" met een korte samenvatting van 0.99.0–0.99.15, in de README "bèta" weg, `docs/koers.md` (1.0.0 ✔, daarna 1.1.0), de testlijst. PR, samenvoegen bij groene CI. Daarna de tag `v1.0.0` en de release met een PowerShell-script (de ontwikkelaar voert het uit; de Windows-bouw start vanzelf), mijlpaal 1.0.0 dicht. |

## Na 1.0.0 (1.1.0, tot de demo)
#194 [hervatten](../hervatten.md) na een onverwacht einde, #158 (de lijsten van L3), #161 (Bijlage 1), de handleiding van
Getallenkennis, wat het kind en de testlijst vinden. Geparkeerd
blijven: #95, #128, #142–#144, #157, #168, #179, [windows-scholen](../windows-scholen.md), avatar Fase D,
[vaardigheidspunten](../vaardigheidspunten.md). De laatste 2 weken vóór de demo niets nieuws.
