"""Wat een kind bij een toets anders krijgt (werk/toetsen.md, "Aanpassingen"). We bewaren de maatregel, nooit waarom: dat is een
gezondheidsgegeven van een kind.

De leraar stelt ze één keer in bij het kind (Instellingen.aanpassing). Een toets kan er voor één keer van afwijken
(Publicatie.aanpassingen): per kind op deze computer, of per klasnummer voor een kind van een andere computer."""

import re
from dataclasses import dataclass, fields

ZONDER = -1                      # geen tijdslimiet
TIJDEN = (0, 25, 50, ZONDER)     # % meer tijd: wat klaarstaat in het menu; een eigen getal kan ook
MEEST = 200


@dataclass(frozen=True)
class Aanpassing:
    tijd: int = 0                # zoveel % meer tijd, of ZONDER

    def __bool__(self):
        return self != Aanpassing()

    def limiet(self, minuten):
        """De minuten voor dit kind, naar boven afgerond, of None zonder limiet."""
        return None if not minuten or self.tijd == ZONDER else -(-minuten * (100 + self.tijd) // 100)

    @property
    def teksten(self):
        """Elke maatregel in gewone taal, voor het verslag en de menu's."""
        return [tijd_tekst(self.tijd)] if self.tijd else []

    @property
    def tekst(self):
        return " · ".join(self.teksten) or "geen"

    def data(self):
        """Alleen wat afwijkt, voor de databank."""
        return {f.name: getattr(self, f.name) for f in fields(self) if getattr(self, f.name) != f.default}


def tijd_tekst(tijd):
    return "geen tijdslimiet" if tijd == ZONDER else f"{tijd} % meer tijd" if tijd else "gewoon"


def lees(data):
    """De Aanpassing uit bewaarde gegevens; wat niet klopt, geldt niet."""
    d = data if isinstance(data, dict) else {}
    tijd = d.get("tijd", 0)
    return Aanpassing(tijd if type(tijd) is int and (tijd == ZONDER or 0 <= tijd <= MEEST) else 0)


def schoon(data):
    """{kind-id of klasnummer: gegevens}, zonder wat niet klopt."""
    return {str(wie): lees(d).data() for wie, d in data.items()} if isinstance(data, dict) else {}


def klasnummer(kind):
    """"12" bij een kind van een andere computer (toetsmap.gast), anders ""."""
    m = re.search(r"\((\d+)\)$", kind.naam)
    return m[1] if m else ""


def voor(publicatie, kind, inst):
    """Wat er bij deze toets voor dit kind geldt."""
    for wie in (kind.id, klasnummer(kind)):
        if wie and wie in publicatie.aanpassingen:
            return lees(publicatie.aanpassingen[wie])
    return lees(inst.aanpassing)
