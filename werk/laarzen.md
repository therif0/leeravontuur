# De laars komt terug: de avatar voor wie alle badges heeft

**Status:** gebouwd op branch `laars-avatar` (25/12/2026), na de nieuwe naam (1.52.0) als eigen versie naar `main`

## Waarom
- De ontwikkelaar (25/12): waar kan het logo terugkomen? En: is er een ultieme avatar voor wie alle badges heeft?
- Er waren 12 badges, en wie ze alle 12 had, kreeg daar niets voor.

## Het thema: je bent aangekomen
De laars staat waar je vertrekt (het titelscherm). Ze komt alleen terug waar je **aankomt**: bij de laatste badge. Later misschien ook op de laatste
bladzijde van een eiland in het dagboek ([avontuur.md](avontuur.md)). Nooit in oefeningen, menu's of rapporten.

## Gekozen (de ontwikkelaar, 25/12, getekend met Claude Design)
- Een 13de badge, *Zevenmijl*, voor wie de 12 andere heeft. Ze staat van in het begin op het scherm met de badges.
- Daarbij horen een **lichaamsvorm** *Laars* en een kleur *Laarzengeel*. Ze zijn niet te koop. De laars kan ook in de 9 andere kleuren.
- Elke hoed, elk haar, elke uitdrukking en elk huisdier past erop, ook op het kleine figuurtje voor het dagboek.

## Keuzes (anders dan in de code van Claude Design)
- Het doel van 12 staat nergens als getal: het programma telt de andere badges. Komt er een bij, dan gaat het doel vanzelf mee. Wie de laars al had,
  houdt ze.
- De melding noemt allebei: *In je kast: Laars + Laarzengeel!*
- *De volgende* in het hoofdmenu wijst nooit naar deze badge, maar naar een waar het kind zelf iets voor kan doen.

## Bewijs
- De volledige suite met de lange aapjestest is groen (146 testbestanden, 2657 tests).
- 4000 willekeurige avatars, elk met de 8 uitdrukkingen en het kleine figuurtje: precies gelijk aan 1.51.0.
- In tmux 120×30: een kind met 11 badges, dan de 12de. *Zevenmijl* en de laars komen er meteen bij, en de laars staat in de kast en het hoofdmenu.

## Nog te doen, bij het uitbrengen
- [ ] `VERSIE`, `CHANGELOG.md`, `docs/testlijst.md`
- [ ] de schermafdruk van de badges (`avatar-badges`) en de snelgids: daar staat nog *12 badges*
