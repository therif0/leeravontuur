# Omtrek, oppervlakte en volume berekenen (formules)

**Status:** gebouwd in 0.50.0 (W5), volgens de kaart [wiskunde/README.md](../../wiskunde/README.md) (de keuzes en afwijkingen staan daar). Wat niet op de computer kan, is geschrapt; de L1–L2-stukken komen na de demo.
Hieronder het oorspronkelijke voorstel (idee, uit het leerplan Op.stap).
**Vak › domein:** Wiskunde › Meten (Oppervlakte en omtrek, Formules bestaan) · **Leerjaren:** L3–L6 · **Op.stap:**
Meten en metend rekenen › Lengte – oppervlakte – inhoud/volume › Indirect meten · **Minimumdoelen:** 4-2.3.x (omtrek
en oppervlakte vierkant, rechthoek, samengestelde figuren), 6-2.3.x (veelhoeken, cirkel met π ≈ 3,14; oppervlakte en
volume kubus, balk, cilinder)

## Waarom
✔ Oppervlakte en omtrek op het rooster en Formules (L4–L6: rechthoek, vierkant, driehoek, parallellogram, trapezium,
cirkel, balk, kubus). Vergeleken met Op.stap:
- de **ruit** (L5) en de **regelmatige veelhoek** (L6) ontbreken;
- de **oppervlakte van ruimtefiguren** (kubus, balk, cilinder als som van de grensvlakken; L6) en het **volume van een
  cilinder** (L6) ontbreken;
- Op.stap wil dat het kind de formule **afleidt** door om te structureren (een parallellogram knippen tot een
  rechthoek) en **in woorden** kent;
- **zelfde oppervlakte, andere omtrek** (L5);
- de **hoogte** als afstand tot de overstaande zijde of het overstaande hoekpunt (L5).

## Wat het kind moet kennen en kunnen
| Leerjaar | Formules (in woorden, paraat) | Kunnen |
|---|---|---|
| L3 | omtrek meten | – |
| L4 | omtrek veelhoek = som van de zijden; opp. vierkant en rechthoek = basis × hoogte | omtrek en oppervlakte van samengestelde figuren (rechthoeken) |
| L5 | + opp. driehoek, parallellogram, ruit; hoogte; straal, diameter | formules toepassen; + willekeurige figuren omstructureren |
| L6 | + omtrek en opp. cirkel (π ≈ 3,14); opp. trapezium, regelmatige veelhoek; opp. kubus, balk, cilinder; volume kubus, balk, cilinder | oppervlakte en volume van ruimtefiguren; + prisma, kegel, piramide |

## Oefeningen (voorstel)
| Oefening | Voorbeeld | Nu |
|---|---|---|
| Op het rooster | tel de vierkantjes / de randjes | ✔ |
| Formule | rechthoek 8 cm op 5 cm: opp. ▢ | ✔ |
| Ruit en regelmatige veelhoek | ruit, diagonalen 6 en 4 cm | nieuw |
| Opp. van een balk | 3 paar grensvlakken | nieuw |
| Volume cilinder | straal 5 cm, hoogte 10 cm | nieuw |
| Welke formule? | kies de formule bij de figuur | nieuw |
| Zelfde oppervlakte, andere omtrek | welke 2 figuren hebben dezelfde oppervlakte? | nieuw |

## Leerstof
| Figuur | Omtrek | Oppervlakte |
|---|---|---|
| vierkant | 4 × zijde | zijde × zijde |
| rechthoek | 2 × (lengte + breedte) | lengte × breedte |
| driehoek | som van de zijden | basis × hoogte : 2 |
| parallellogram | som van de zijden | basis × hoogte |
| ruit | 4 × zijde | grote diagonaal × kleine diagonaal : 2 |
| trapezium | som van de zijden | (grote basis + kleine basis) × hoogte : 2 |
| regelmatige veelhoek | aantal zijden × zijde | omtrek × apothema : 2 |
| cirkel | diameter × π | straal × straal × π |

Volume: balk = lengte × breedte × hoogte; kubus = ribbe × ribbe × ribbe; cilinder = opp. grondvlak × hoogte.

## Denkfouten
| Code | Het kind doet | Wat het programma zegt |
|---|---|---|
| `fm_omtrek_opp` | geeft de oppervlakte waar de omtrek gevraagd is | bestaat al |
| `fm_driehoek_halveren` | vergeet ": 2" bij de driehoek | "Een driehoek is de helft van een parallellogram." |
| `fm_cirkel_straal_diameter` | omtrek = straal × π | "Omtrek = diameter × π. De diameter is 2 keer de straal." |

## Gekozen
- (nog niets)

## Open vragen
1. **Formules afleiden** (Op.stap) in de terminal: een figuur die je knipt en verschuift met halve blokjes?
   **Aanbeveling:** in de leerstof als stappenplaatje, niet als oefening.
2. **Ruimtefiguren** (oppervlakte en volume): hier of bij [wiskunde-ruimtefiguren.md](ruimtefiguren.md)?
   **Aanbeveling:** het rekenen hier, het herkennen en de ontvouwingen daar.

## Fasen
Pas als alles gekozen is.
