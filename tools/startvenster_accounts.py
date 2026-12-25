"""Proef met 2 Windows-accounts (startvenster/proef.ps1): het kind oefent op een gewone account, de ouder wist als beheerder het wachtwoord.

Gebruik: startvenster_accounts.py kind-maakt|beheerder-wist|kind-kijkt MAP    (MAP = de gegevens van het kind)
Alleen de vraag van Windows zelf wordt hier overgeslagen: die kan enkel een mens beantwoorden."""

import os
import sys
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from leeravontuur.kern import beheerder, slot, wachtwoord  # noqa: E402
from leeravontuur.kern.opslag import Opslag  # noqa: E402


def kind_maakt():
    opslag = Opslag.open()
    opslag.nieuw_kind("Mila", "5")
    opslag.zet_ouder_wachtwoord(wachtwoord.maak("geheim"))
    opslag.sluit()


def beheerder_wist():
    with mock.patch.object(beheerder, "is_beheerder", return_value=True):
        code = beheerder.wis_wachtwoord()
    assert code == beheerder.GEWIST, beheerder.TEKST[code]


def kind_kijkt():
    """Alles van het kind is er nog, en de account van het kind kan er nog altijd in schrijven."""
    assert slot.neem(), "het slot is niet vrij"
    opslag = Opslag.open()
    assert opslag.leest and opslag.bewaart, "de gegevens zijn niet meer te lezen of te bewaren"
    assert not opslag.ouder_wachtwoord(), "het wachtwoord is er nog"
    assert [k.naam for k in opslag.kinderen()] == ["Mila"], "het kind is weg"
    opslag.nieuw_kind("Noor", "4")
    opslag.sluit()
    opslag = Opslag.open()
    assert len(opslag.kinderen()) == 2, "er wordt niets meer bewaard"
    opslag.sluit()


STAPPEN = {"kind-maakt": kind_maakt, "beheerder-wist": beheerder_wist, "kind-kijkt": kind_kijkt}

if __name__ == "__main__":
    os.environ["LEERAVONTUUR_DATA"] = sys.argv[2]
    STAPPEN[sys.argv[1]]()
    print(f"{sys.argv[1]}: in orde")
