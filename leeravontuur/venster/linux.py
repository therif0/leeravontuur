"""Wat het startvenster op Linux van de computer nodig heeft: een terminal om Zevenmijl in te openen, en een plaats in het menu.

Elke terminal heeft zijn eigen woorden voor de maat en de opdracht. Die van het bureaublad gaat voor; lukt ze niet, dan de volgende. Een terminal
zonder maat krijgt ze van Zevenmijl zelf (--venster)."""

import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path

from .. import MAKER, NAAM, NAAM_TOETSEN, VERSIE

PAKKET = Path(__file__).resolve().parents[1]
STARTER = PAKKET.parent / "zevenmijl-linux.sh"      # niet leeravontuur.py: dit haalt eerst de nieuwste versie op (#340)

# naam → de woorden vóór de opdracht ({b} en {h} = kolommen en regels, {px} en {py} = ongeveer zo groot in beeldpunten)
TERMINALS = {
    "konsole": ["--hide-menubar", "--hide-tabbar", "-p", "TerminalColumns={b}", "-p", "TerminalRows={h}", "-e"],
    "gnome-terminal": ["--hide-menubar", "--geometry={b}x{h}", "--"],
    "ptyxis": ["--new-window", "--"],
    "kgx": ["--"],
    "xfce4-terminal": ["--disable-server", "--hide-menubar", "--geometry={b}x{h}", "-x"],
    "mate-terminal": ["--disable-factory", "--hide-menubar", "--geometry={b}x{h}", "-x"],
    "tilix": ["--geometry={b}x{h}", "-e"],
    "lxterminal": ["--no-remote", "--geometry={b}x{h}", "-e"],
    "qterminal": ["-geometry", "{px}x{py}", "-e"],
    "kitty": ["-o", "remember_window_size=no", "-o", "initial_window_width={b}c", "-o", "initial_window_height={h}c"],
    "alacritty": ["-o", "window.dimensions.columns={b}", "-o", "window.dimensions.lines={h}", "-e"],
    "foot": ["-W", "{b}x{h}"],
    "wezterm": ["start", "--"],
    "ghostty": ["--window-width={b}", "--window-height={h}", "-e"],
    "xdg-terminal-exec": [],
    "x-terminal-emulator": ["-e"],
    "xterm": ["-geometry", "{b}x{h}", "-fa", "Monospace", "-fs", "11", "-e"],
}
EEN_TEKST = ("tilix", "lxterminal", "qterminal")     # deze willen de hele opdracht als één woord
VAN_BUREAUBLAD = {"KDE": ["konsole"], "GNOME": ["ptyxis", "gnome-terminal", "kgx"], "XFCE": ["xfce4-terminal"], "MATE": ["mate-terminal"],
                  "X-CINNAMON": ["gnome-terminal"], "LXDE": ["lxterminal"], "LXQT": ["qterminal"]}
WACHT = 1.0      # zo lang (in seconden) krijgt een terminal de tijd om te zeggen dat het niet lukt


def terminals(bureaublad=None):
    """De terminals die er zijn, die van het bureaublad eerst."""
    delen = (os.environ.get("XDG_CURRENT_DESKTOP", "") if bureaublad is None else bureaublad).upper().split(":")
    eerst = [t for d in delen for t in VAN_BUREAUBLAD.get(d, [])]
    return [t for t in dict.fromkeys([*eerst, *TERMINALS]) if shutil.which(t)]


def opdracht(terminal, maat, wat):
    b, h = map(int, maat.split("x"))
    return [terminal, *(w.format(b=b, h=h, px=b * 10 + 40, py=h * 21 + 60) for w in TERMINALS[terminal]), *([shlex.join(wat)] if terminal in EEN_TEKST else wat)]


def open_terminal(maat, wat, map_):
    """Opent een terminal met deze opdracht erin. False als er geen is die wil."""
    for t in terminals():
        try:
            p = subprocess.Popen(opdracht(t, maat, wat), cwd=map_, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
        except OSError:
            continue
        einde = time.monotonic() + WACHT
        while p.poll() is None and time.monotonic() < einde:
            time.sleep(0.05)
        if not p.returncode:       # nog bezig, of klaar zonder fout (dan opende hij een venster in een ander proces)
            return True
    return False


# ---- het menu van de computer ----------------------------------------------------------
def _tussen_aanhalingstekens(pad):
    """Een pad in de regel Exec: hier betekenen " ` $ \\ en % iets."""
    tekst = str(pad)
    for teken in '\\"`$':
        tekst = tekst.replace(teken, "\\" + teken)
    return '"' + tekst.replace("\\", "\\\\").replace("%", "%%") + '"'


def _bestanden():
    """[(pad, inhoud)]. De bestanden houden hun oude naam: zo vervangt de nieuwe snelkoppeling de oude, en staan er geen 2 in het menu."""
    map_ = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "applications"
    icoon = PAKKET / "inhoud" / "icoon" / "zevenmijl.png"
    for bestand, naam, argumenten, klas in (("leeravontuur", NAAM, "", f"StartupWMClass={NAAM}\n"),
                                            ("leeravontuur-toetsen", NAAM_TOETSEN, " --startvenster --toets", "")):
        yield map_ / f"{bestand}.desktop", (
            f"[Desktop Entry]\nType=Application\nName={naam}\nComment=Leerprogramma van {MAKER}\n"
            f"Exec=sh {_tussen_aanhalingstekens(STARTER)}{argumenten}\nTerminal=false\nIcon={icoon}\n{klas}Categories=Education;\n")


def zet_in_menu():
    """Zet Zevenmijl en Zevenmijl Toetsen in het menu. Geeft de bestanden die veranderd zijn. OSError als het niet kan."""
    veranderd = []
    for pad, tekst in _bestanden():
        if not pad.is_file() or pad.read_text(encoding="utf-8", errors="replace") != tekst:
            pad.parent.mkdir(parents=True, exist_ok=True)
            pad.write_text(tekst, encoding="utf-8")
            veranderd.append(pad)
    oud = pad.parent / "eenheden-oefenen.desktop"
    if oud.exists():
        oud.unlink()
    return veranderd


def _versie(pakket):
    """De versie van een kopie van Zevenmijl als getallen; (0,) als die er niet meer is."""
    try:
        return tuple(int(d) for d in re.search(r'VERSIE = "([\d.]+)"', (pakket / "__init__.py").read_text(encoding="utf-8"))[1].split("."))
    except (OSError, TypeError, ValueError):
        return (0,)


def in_menu_bij_start():
    """Bij elke start komt deze kopie in het menu, behalve als daar een nieuwere staat: wie een nieuwe zip uitpakt, start vanaf dan de nieuwe.
    Geeft of Zevenmijl er voor de eerste keer in komt."""
    try:
        pad, _ = next(_bestanden())
        oud = pad.read_text(encoding="utf-8", errors="replace") if pad.is_file() else ""
        icoon = next((r[5:] for r in oud.splitlines() if r.startswith("Icon=")), "")
        if icoon.count("/") > 3 and _versie(Path(icoon).parents[2]) > _versie(PAKKET):
            return False
        zet_in_menu()
        return not oud
    except OSError:
        return False
