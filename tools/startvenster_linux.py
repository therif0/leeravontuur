"""Proef van het startvenster op een echte Linux, met 2 accounts (als root, in een wegwerpcomputer: GitHub of een container).

Gebruik: python3 tools/startvenster_linux.py    (vraagt useradd en su; tkinter, Xvfb en xterm als ze er zijn)
1. Het kind start vanuit de terminal: de keuzes als tekst, de ini, en Zevenmijl in het menu.
2. Met een bureaublad: het venster, een klik op Start, en Zevenmijl opent echt in een terminal.
3. De ouder wist het wachtwoord met sudo. Alles van het kind blijft van het kind, en het kind werkt verder."""

import os
import pwd
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

WORTEL = Path(__file__).resolve().parent.parent
KIND = "zmproef"
KLIK = """
import sys
sys.path.insert(0, ".")
from leeravontuur.venster import startvenster as s
echt = s.Venster.__init__
def open_en_klik(self, *a, **k):
    echt(self, *a, **k)
    self.wortel.after(300, self.vinkje.invoke)
    self.wortel.after(800, self.klaar)
s.Venster.__init__ = open_en_klik
sys.exit(s.main())
"""


def als_kind(opdracht, tekst=None, tty=False):
    if tty:      # script geeft een echte terminal, zoals bij een ouder
        opdracht = f"script -qec {sh(opdracht)} /dev/null"
    r = subprocess.run(["su", "-", KIND, "-s", "/bin/sh", "-c", opdracht], input=tekst, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, f"{opdracht}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}"
    return r.stdout


def sh(tekst):
    return "'" + str(tekst).replace("'", "'\\''") + "'"


def wacht(wat, klaar, seconden=20):
    for _ in range(seconden * 4):
        if klaar():
            return
        time.sleep(0.25)
    raise AssertionError(f"{wat} lukt niet binnen {seconden} seconden")


def main():
    assert os.geteuid() == 0, "deze proef draait als root"
    subprocess.run(["useradd", "-m", KIND], check=True)
    thuis = Path(pwd.getpwnam(KIND).pw_dir)
    gegevens = thuis / ".local" / "share" / "leeravontuur"
    weg = shutil.ignore_patterns(".git", "__pycache__", "node_modules")
    try:
        with tempfile.TemporaryDirectory() as ouder:                    # alleen root kan erin: het wissen mag daar niet over struikelen
            van_kind, van_ouder = thuis / "Zeven mijl", Path(ouder) / "zevenmijl"
            for doel in (van_kind, van_ouder):
                shutil.copytree(WORTEL, doel, ignore=weg)
            subprocess.run(["chown", "-R", f"{KIND}:", str(van_kind)], check=True)
            start = f"cd {sh(van_kind)} && export PYTHONDONTWRITEBYTECODE=1 PATH={sh(os.environ['PATH'])} && "

            # 4 = Kleuren, 2 = de 2de keuze; dan een leeg antwoord: sluiten
            uit = als_kind(start + "DISPLAY= WAYLAND_DISPLAY= sh zevenmijl-linux.sh", "4\n2\n\n", tty=True)
            assert "Kleuren: Kleurenblind" in uit, uit
            assert "kleuren = rood-groen" in (gegevens / "zevenmijl.ini").read_text(encoding="utf-8")
            menu = "".join(p.read_text(encoding="utf-8") for p in (thuis / ".local" / "share" / "applications").glob("*.desktop"))
            assert f'Exec=sh "{van_kind}/zevenmijl-linux.sh"\n' in menu, menu
            print("1. als tekst: in orde")

            if all(map(shutil.which, ("Xvfb", "xterm"))) and subprocess.run(["python3", "-c", "import tkinter"], capture_output=True).returncode == 0:
                scherm = subprocess.Popen(["Xvfb", ":97", "-screen", "0", "1600x1000x24", "-ac"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                try:
                    time.sleep(2)
                    als_kind(f"{start}DISPLAY=:97 XDG_CURRENT_DESKTOP= python3 -c {sh(KLIK)} </dev/null")
                    wacht("Zevenmijl openen", (gegevens / "leeravontuur.db").is_file)
                    print("2. met een venster: in orde")
                finally:
                    subprocess.run(["pkill", "-u", KIND], check=False)
                    scherm.terminate()
                    time.sleep(1)
                shutil.rmtree(gegevens)
            else:
                print("2. overgeslagen: geen tkinter, Xvfb of xterm")

            accounts = f"{start}python3 tools/startvenster_accounts.py %s {sh(gegevens)}"
            als_kind(accounts % "kind-maakt")
            r = subprocess.run(["sh", str(van_ouder / "zevenmijl-linux.sh")], input="1\n", capture_output=True, text=True, timeout=60, cwd="/",
                               env={**os.environ, "SUDO_UID": "0"})
            assert r.returncode == 0 and "Het wachtwoord is gewist" in r.stdout, r.stdout + r.stderr
            vreemd = [p for p in thuis.rglob("*") if p.lstat().st_uid != pwd.getpwnam(KIND).pw_uid]
            assert not vreemd, f"niet meer van het kind: {vreemd}"
            als_kind(accounts % "kind-kijkt")
            print("3. het wachtwoord wissen: in orde")
    finally:
        subprocess.run(["pkill", "-u", KIND], check=False)
        subprocess.run(["userdel", "-r", KIND], capture_output=True)


if __name__ == "__main__":
    main()
    sys.exit(0)
