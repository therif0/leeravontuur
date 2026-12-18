# Naar 1.0.0: wat nog moet

**Status:** voorstel (Claude, 18/12/2026). Wacht op de antwoorden en "actie" van de vader. Vervangt het "Voorstel
1.0.0" onderaan [pdca.md](pdca.md).

## Hervatten (na een compact: lees eerst dit)
- **Nu:** voorstel; de vragen hieronder.
- **Wacht op de vader:** de bevindingen van zijn manuele controle (testlijst), de vragen 1–4, "actie".
- **Bewijs per versie:** volledige suite, aapjestest, tmux 80×24, `python3 docs/tools/handleiding.py --controleer`.
- **Valkuilen:** na het bouwen de status van dit bestand bijwerken en het verhuizen (regel van 16/12); 1.0.0 brengt
  niets nieuws.

## Waar we staan
- ✔ Wiskunde W1–W9 (0.46–0.54), Taal T1–T11 (0.55–0.65), Frans F1–F9 en Frans compleet (0.66–0.99.0).
- ✔ De PDCA: elke module nagekeken, de handleiding herschreven (0.99.1–0.99.7).
- ✔ Daarna: Gemengd in Wiskunde (0.99.8), Frans in het Frans (0.99.9–0.99.14), Getallenkennis (0.99.12).
- ✔ De structuurkaart tot 0.99.14, `werk/` opgeruimd, de tags en releases v0.99.1–v0.99.14.
- Mijlpaal 1.0.0: geen open issues.

## Wat nog moet vóór 1.0.0
1. **De manuele controle van de vader** (`docs/testlijst.md`): elke fout die het kind merkt → herstelversie 0.99.15
   (een test per fout).
2. **De zoon test de top 5** (zie [pdca.md](pdca.md), ± 10 minuten elk): wat hij zegt, komt in `feedback.txt` of een
   issue; een fout die hij merkt, gaat voor.
3. **Kleine open stukken** (voorstel, de vader kiest):
   - #145: 3 keuzes van W9 bevestigen (ja/nee per keuze).
   - #158: de dunne lijsten van leerjaar 3 aanvullen (5 onderwerpen, ± 12 → 30 kaartjes). **Aanbeveling: ja, vóór
     1.0** (het product: een kind van het 4de ziet anders snel dezelfde vragen).
   - #199: dode code en dubbels weg (het kind merkt niets). **Aanbeveling: ja, vóór 1.0** (klein, met de suite).
   - #161: de Franse woordenlijst naast Bijlage 1 leggen. Kan alleen met de pdf op de computer van de vader.
     **Aanbeveling: na 1.0 (1.1)**, tenzij de vader de lijst eerder doorgeeft.
   - De handleiding: Getallenkennis beschrijven (staat in `NOG_TE_BESCHRIJVEN`), en kijken of Gemengd en Frans in het
     Frans (0.99.8–0.99.14) erin staan.
4. **1.0.0 zelf** (zonder nieuwe functies): `VERSIE`, in de CHANGELOG "1.0.0" met een korte samenvatting, in de
   README "bèta" weg, `docs/koers.md` (1.0.0 ✔, daarna 1.1.0), de testlijst bij. PR, samenvoegen bij groene CI. Daarna
   de tag `v1.0.0` en de release met een PowerShell-script (de vader voert het uit; de Windows-bouw start vanzelf),
   mijlpaal 1.0.0 dicht.

## Fasen (na "actie")
| Versie | Wat |
|---|---|
| 0.99.15 | de fouten uit de controle van de vader en de zoon |
| 0.99.16 | #158 de lijsten van L3, #199 opruimen, #145 de keuzes, de handleiding (Getallenkennis) |
| 1.0.0 | alleen de versie, de documenten en de release |

Zijn er geen fouten uit de controle, dan valt 0.99.15 weg.

## Na 1.0.0 (1.1.0, tot de demo)
#194 [hervatten](hervatten.md) na een onverwacht einde, #161, wat het kind en de testlijst vinden. Geparkeerd
blijven: #95, #128, #142–#144, #157, #168, #179, [windows-scholen](windows-scholen.md), avatar Fase D,
[vaardigheidspunten](vaardigheidspunten.md). De laatste 2 weken vóór de demo niets nieuws.

## Vragen aan de vader
1. Wat vond je bij je manuele controle? (of: niets)
2. Test de zoon de top 5 nog vóór 1.0, of laten we dat los?
3. #158 en #199 vóór 1.0 (aanbeveling), of na 1.0?
4. #145: de 3 keuzes van W9 (zie het issue).
