"""Een blad bewaren als bestand en openen in de browser."""

import os
import shutil
import subprocess
import sys
import webbrowser

MAP = "Afdrukken"        # in Documenten › Leeravontuur


def bewaar(map_, code, tekst):
    """Schrijft het blad en geeft het pad. Dezelfde code = hetzelfde bestand. OSError als het niet kan."""
    waar = map_ / MAP
    waar.mkdir(parents=True, exist_ok=True)
    pad = waar / f"blad-{code}.html"
    pad.write_text(tekst, encoding="utf-8", newline="\n")
    return pad


def toon(pad):
    """Opent het bestand in de browser. False als dat niet kan (dan toont het scherm waar het staat)."""
    try:
        if sys.platform.startswith("linux"):      # stil, en nooit een browser in de terminal zelf
            open_ = shutil.which("xdg-open")
            if not open_ or not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
                return False
            subprocess.Popen([open_, str(pad)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
            return True
        return bool(webbrowser.open(pad.absolute().as_uri()))
    except Exception:  # noqa: BLE001 (geen browser: het bestand staat er wel)
        return False
