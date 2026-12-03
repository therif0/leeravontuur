# Licenties verkopen en de broncode sluiten

**Status:** idee, in overleg (4/12/2026). Iemand wil misschien licenties kopen. Dit bestand zet op een rij wat er nu
geldt, wat kan en wat er technisch nodig is. Er wordt niets gebouwd en niets aan de repo-instellingen veranderd voor
de vader "actie" zegt. **Geen juridisch advies:** laat de licentie en het contract nakijken door een jurist.

## Wat er nu geldt
- De repo `therif0/leeravontuur` is **openbaar** (public). De code en de inhoud staan onder **CC BY-NC-SA 4.0**
  (`LICENSE`, `leeravontuur/__init__.py: LICENTIE`, getoond bij `--versie` en op het startscherm).
- Houder van het auteursrecht: Solve It Now (`LICENSE`). Bijna alle code is met Claude gemaakt in opdracht van de
  vader (122 van de 191 commits).
- Het doel in `CLAUDE.md` en `docs/koers.md`: "gratis voor alle Vlaamse kinderen".
- Alleen de standaardbibliotheek (plus `windows-curses` op Windows), Python 3.10+, offline, geen accounts.

## Wat dat betekent
1. **Wat al openbaar is, blijft vrij** onder CC BY-NC-SA: iedereen die een kopie heeft, mag ze niet-commercieel
   gebruiken, delen en aanpassen. Dat kan je niet terugdraaien. Commercieel gebruik door anderen is wel al verboden (NC).
2. **De houder mag zelf licenties verkopen** (dubbele licentie): CC BY-NC-SA voor iedereen, een betaalde licentie voor
   wie meer wil (bv. een school, een coach, een uitgever). Daarvoor moet vaststaan dat Solve It Now alle rechten heeft
   (code van Claude, eigen inhoud; geen overgenomen teksten of werkbladen van derden, zoals de Rekentaal-bundel).
3. **De broncode sluiten** = vanaf een gekozen versie een private repo en een eigen licentie voor nieuwe versies. Oude
   versies blijven onder CC BY-NC-SA bestaan bij wie ze heeft.
4. Dit botst met "gratis voor alle Vlaamse kinderen". De vader kiest het model (vraag 1).

## Technisch: een licentie in het programma
Python is altijd leesbaar. Elke controle in het programma zelf kan iemand omzeilen; ze houdt eerlijke klanten eerlijk.
De echte bescherming is het contract.

| Onderdeel | Voorstel | Waarom |
|---|---|---|
| Licentiebestand | een klein JSON-bestand per klant (naam, soort, aantal kinderen of toestellen, einddatum), **ondertekend** door Solve It Now | werkt offline, geen server, geen gegevens van kinderen die reizen (GDPR) |
| Handtekening | **Ed25519**: de geheime sleutel blijft bij Solve It Now, het programma heeft alleen de publieke sleutel | met een geheime sleutel in het programma (HMAC) kan iedereen zelf licenties maken |
| Controle | `kern/licentie.py` (geen curses): lezen, de handtekening nakijken, einddatum, wat de licentie toelaat | past in de lagen; de standaardbibliotheek heeft geen Ed25519: een kleine eigen controle in zuiver Python (alleen verifiëren), of één extra pakket voor de betaalde versie |
| Wat zonder licentie | bv. de gratis versie blijft werken; de licentie zet extra's aan (meer kinderen, coachdeel, examens …) | nooit een kind dat midden in een oefening geblokkeerd wordt (gouden regel 5) |
| Verdelen | een gebouwd programma per systeem (Nuitka maakt er machinecode van; PyInstaller pakt alleen bytecode in, die is makkelijk terug te lezen) | de klant krijgt geen leesbare broncode |
| Repo | private repo; de CI blijft (let op: op een private repo kost macOS 10 keer zoveel minuten) | |
| Licentiesleutels maken | een klein script buiten het programma (`tools/`, niet meegeleverd) | de geheime sleutel nooit in de repo |

## Vragen voor de vader
1. **Het model:** gratis voor gezinnen en betalend voor scholen/coaches (dubbele licentie) · of alles betalend · of eerst
   alleen een contract met die ene koper, zonder iets aan het programma?
2. **Wie koopt en wat?** Een school, een coach, een uitgever? Per kind, per toestel, per jaar?
3. **Wanneer de repo privé?** Nu (dan blijft alleen wat al openbaar is vrij) · of pas na een gesprek met de koper?
4. **Mag er één extra pakket** in de betaalde versie (voor de handtekening), of blijft alles standaardbibliotheek?
5. **Jurist:** wie kijkt de licentietekst en de rechten op de code na?

**Aanbeveling (Claude):** 1 → dubbele licentie (gratis blijft gratis, de koper betaalt voor extra's of voor een eigen
versie); 3 → de repo privé zetten zodra de vader beslist, want elke nieuwe versie die openbaar staat, blijft vrij;
4 → standaardbibliotheek met een eigen Ed25519-controle; eerst een jurist, dan bouwen.

## Fasen (pas na "actie")
1. Juridisch en organisatorisch (de vader): de keuze van het model, de licentietekst, de repo privé.
2. `kern/licentie.py` + tests (geldig, vervalst, verlopen, ontbrekend bestand: nooit een crash) en een script om
   licenties te maken buiten het programma.
3. Het startscherm en `--versie` tonen de licentie; het ouderdeel toont van wie ze is en tot wanneer.
4. Gebouwde versies per systeem (Nuitka) in de CI, en de uitleg voor klanten.
