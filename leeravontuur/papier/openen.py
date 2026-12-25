"""Een blad bewaren als bestand en openen in de browser; een map of een mail openen."""

import os
import shutil
import subprocess
import sys
import webbrowser

MAP = "Afdrukken"        # in Documenten › Zevenmijl


def bewaar(map_, naam, tekst):
    """Schrijft het blad en geeft het pad. Dezelfde naam = hetzelfde bestand. OSError als het niet kan."""
    return schrijf(map_ / MAP, f"{naam}.html", tekst)


def schrijf(waar, naam, tekst):
    """Eén bestand in deze map; geeft het pad. OSError als het niet kan."""
    waar.mkdir(parents=True, exist_ok=True)
    pad = waar / naam
    pad.write_text(tekst, encoding="utf-8", newline="\n")
    return pad


def toon(pad):
    """Opent het bestand in de browser, of de map in de verkenner. False als dat niet kan (dan toont het scherm waar het staat)."""
    return link(str(pad) if sys.platform.startswith("linux") else pad.absolute().as_uri())


def toon_in_map(pad):
    """Opent de map met het bestand erin. Op Windows is het al aangeduid in de verkenner. False als dat niet kan."""
    if sys.platform != "win32":
        return toon(pad.parent)
    try:        # één tekst en geen lijst: de verkenner wil de aanhalingstekens alleen rond het pad
        subprocess.Popen(f'explorer.exe /select,"{pad.absolute()}"')
        return True
    except OSError:
        return toon(pad.parent)


def link(doel):
    """Opent een link (bv. mailto:) of een pad met het programma dat er op deze computer voor dient. False als dat niet kan."""
    try:
        if sys.platform.startswith("linux"):      # stil, en nooit een browser in de terminal zelf
            open_ = shutil.which("xdg-open")
            if not open_ or not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
                return False
            subprocess.Popen([open_, doel], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
            return True
        return bool(webbrowser.open(doel))
    except Exception:  # noqa: BLE001 (geen browser of mailprogramma: het bestand staat er wel)
        return False
