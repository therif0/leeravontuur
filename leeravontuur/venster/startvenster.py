"""Het startvenster op Linux (werk/startvenster.md): zoals Zevenmijl.exe op Windows. Een gewoon venster met tkinter, dat op elk bureaublad werkt.
Is tkinter er niet, dan dezelfde keuzes als tekst in de terminal. Wie het met sudo opent, krijgt alleen het stuk over het wachtwoord.

Wat er te kiezen valt, staat in inhoud/startvenster.json; de logica in kern/startkeuze.py."""

import os
import subprocess
import sys

from .. import NAAM
from ..kern import beheerder
from ..kern.startkeuze import KLEIN, Start, accounts
from . import linux

ACHTER, VAK, TEKST, ZACHT, GOUD, RAND = "#1e1e1e", "#303030", "#f0f0f0", "#c0c0c0", "#ffd700", "#8a8a8a"
BREED = 440
PROGRAMMA = str(linux.PAKKET.parent / "leeravontuur.py")


def _knopnaam(tekst):
    """'&Start' → ('Start', 0): de letter met een streepje eronder werkt met Alt."""
    plaats = tekst.find("&")
    return tekst.replace("&", "", 1), plaats


class Venster:
    def __init__(self, tk, start, bericht=""):
        from tkinter import font, ttk
        self.tk, self.ttk, self.start = tk, ttk, start
        self.doe = None                 # waarmee het venster sloot: de extra argumenten, of None
        self.wortel = w = tk.Tk(className=NAAM)
        w.withdraw()
        self.schaal = max(1.0, w.winfo_fpixels("1i") / 96)
        self.letters = {n: font.Font(root=w, family=font.nametofont("TkDefaultFont", root=w).actual("family"), size=n, weight=d)
                        for n, d in ((10, "normal"), (11, "normal"), (16, "bold"), (22, "normal"))}
        w.title(NAAM)
        w.configure(bg=ACHTER, padx=self.px(28), pady=self.px(22))
        w.resizable(False, False)
        self.icoon = tk.PhotoImage(master=w, file=str(linux.PAKKET / "inhoud" / "icoon" / "zevenmijl.png"))
        w.iconphoto(True, self.icoon)
        self._stijl()
        self._kop()
        self._knoppen()
        self.lijsten = {}
        self.lang = max(len(k["naam"]) for i in start.instellingen for k in i["keuzes"])
        for i in start.instellingen:
            if not i["geavanceerd"]:
                self._lijst(i, w)
        self._geavanceerd()
        if bericht:
            self.regel(bericht, 10, ZACHT, w).pack(anchor="w", pady=(self.px(12), 0))
        w.bind("<Escape>", lambda e: w.destroy())
        w.update_idletasks()
        x, y = (w.winfo_screenwidth() - w.winfo_reqwidth()) // 2, (w.winfo_screenheight() - w.winfo_reqheight()) // 3
        w.geometry(f"+{max(0, x)}+{max(0, y)}")
        w.deiconify()

    def px(self, n):
        return round(n * self.schaal)

    def scherm(self):
        return self.wortel.winfo_screenwidth() / self.schaal, self.wortel.winfo_screenheight() / self.schaal

    def _stijl(self):
        s = self.ttk.Style(self.wortel)
        s.theme_use("clam")
        s.configure("TCombobox", fieldbackground=VAK, background=VAK, foreground=TEKST, arrowcolor=TEKST, bordercolor=RAND, lightcolor=VAK, darkcolor=VAK,
                    selectbackground=VAK, selectforeground=TEKST, padding=self.px(5), arrowsize=self.px(14))
        s.map("TCombobox", fieldbackground=[("readonly", VAK)], foreground=[("readonly", TEKST)], bordercolor=[("focus", GOUD)])
        for wat, kleur in (("background", VAK), ("foreground", TEKST), ("selectBackground", GOUD), ("selectForeground", ACHTER)):
            self.wortel.option_add(f"*TCombobox*Listbox.{wat}", kleur)
        self.wortel.option_add("*TCombobox*Listbox.font", self.letters[11])

    def regel(self, tekst, grootte, kleur, waar):
        return self.tk.Label(waar, text=tekst, font=self.letters[grootte], fg=kleur, bg=ACHTER, justify="left", wraplength=self.px(BREED), padx=0)

    def _kop(self):
        rij = self.tk.Frame(self.wortel, bg=ACHTER)
        rij.pack(anchor="w", pady=(0, self.px(18)))
        deel = max(1, round(self.icoon.width() / self.px(72)))
        self.beeld = self.icoon.subsample(deel)
        self.tk.Label(rij, image=self.beeld, bg=ACHTER).pack(side="left", padx=(0, self.px(16)))
        naam = self.tk.Frame(rij, bg=ACHTER)
        naam.pack(side="left")
        self.regel(NAAM, 22, GOUD, naam).pack(anchor="w")
        self.regel(self.start.teksten["motto"], 10, ZACHT, naam).pack(anchor="w")

    def knop(self, waar, sleutel, klik, groot=False):
        tekst, plaats = _knopnaam(self.start.teksten[sleutel])
        voor, achter = (ACHTER, GOUD) if groot else (TEKST, VAK)
        b = self.tk.Button(waar, text=tekst, underline=plaats, command=klik, font=self.letters[16 if groot else 11], fg=voor, bg=achter, relief="flat",
                           activeforeground=voor, activebackground="#ffe34d" if groot else "#424242", highlightthickness=self.px(2),
                           highlightbackground=GOUD if groot else RAND, highlightcolor=TEKST if groot else GOUD, borderwidth=0, pady=self.px(10 if groot else 6))
        b.bind("<Return>", lambda e: b.invoke() and None)
        self.wortel.bind(f"<Alt-{tekst[plaats].lower()}>", lambda e: b.winfo_ismapped() and b.invoke())
        return b

    def _knoppen(self):
        start = self.knop(self.wortel, "start", lambda: self.klaar(), groot=True)
        start.pack(fill="x", pady=(0, self.px(10)))
        start.focus_set()
        rij = self.tk.Frame(self.wortel, bg=ACHTER)
        rij.pack(fill="x", pady=(0, self.px(10)))
        for kolom, (sleutel, extra) in enumerate((("toetsen", "--toets"), ("ouder", "--ouder"))):
            rij.columnconfigure(kolom, weight=1, uniform="knoppen")
            self.knop(rij, sleutel, lambda e=extra: self.klaar(e)).grid(row=0, column=kolom, sticky="ew", padx=(self.px(10) if kolom else 0, 0))

    def _lijst(self, i, waar):
        rij = self.tk.Frame(waar, bg=ACHTER)
        rij.pack(fill="x", pady=self.px(4))
        self.tk.Label(rij, text=i["naam"], font=self.letters[11], fg=TEKST, bg=ACHTER, anchor="w").pack(side="left")
        namen = [k["naam"] for k in i["keuzes"]]
        c = self.ttk.Combobox(rij, values=namen, state="readonly", font=self.letters[11], width=self.lang)
        c.pack(side="right", padx=(self.px(16), 0))

        def gekozen(_):
            self.start.kies(i["id"], i["keuzes"][c.current()])
            c.selection_clear()
        c.bind("<<ComboboxSelected>>", gekozen)
        self.lijsten[i["id"]] = c
        self._toon(i)

    def _toon(self, i):
        self.lijsten[i["id"]].current(i["keuzes"].index(self.start.gekozen[i["id"]]))

    def _geavanceerd(self):
        self.open = self.tk.BooleanVar(self.wortel, False)
        self.meer = self.tk.Frame(self.wortel, bg=ACHTER)
        plaats = self.tk.Frame(self.wortel, bg=ACHTER)      # houdt de plaats van het stuk dat open en dicht gaat
        tekst, letter = _knopnaam(self.start.teksten["geavanceerd"])
        self.vinkje = self.tk.Checkbutton(self.wortel, text=tekst, underline=letter, variable=self.open, font=self.letters[11], fg=TEKST, bg=ACHTER, selectcolor=VAK,
                                          activeforeground=TEKST, activebackground=ACHTER, highlightthickness=self.px(1), highlightbackground=ACHTER, highlightcolor=GOUD, padx=0,
                                          command=lambda: self.meer.pack(in_=plaats, fill="x") if self.open.get() else self._dicht(plaats))
        self.vinkje.pack(anchor="w", pady=(self.px(10), self.px(4)))
        plaats.pack(fill="x")
        self.meer.lift(plaats)
        self.wortel.bind(f"<Alt-{tekst[letter].lower()}>", lambda e: self.vinkje.invoke())
        for i in self.start.instellingen:
            if i["geavanceerd"]:
                self._lijst(i, self.meer)
        self.knop(self.meer, "standaard", self._alles_aanbevolen).pack(fill="x", pady=(self.px(10), 0))

    def _dicht(self, plaats):
        self.meer.pack_forget()
        plaats.configure(height=1)       # een leeg kader houdt anders zijn laatste hoogte

    def _alles_aanbevolen(self):
        self.start.standaard()
        self.start.bewaar()
        for i in self.start.instellingen:
            self._toon(i)

    def klaar(self, *extra):
        self.doe = (self.start.maat(self.scherm()), extra)
        self.wortel.destroy()


def _opdracht(start, maat, extra):
    return [sys.executable, PROGRAMMA, *start.argumenten(maat, extra)]


def _in_dit_venster(opdracht):
    os.execv(opdracht[0], opdracht)


def _meld(tk, tekst):
    if sys.stdin and sys.stdin.isatty():
        print(tekst)
    elif tk:
        from tkinter import messagebox
        wortel = tk.Tk(className=NAAM)
        wortel.withdraw()
        messagebox.showinfo(NAAM, tekst, parent=wortel)
        wortel.destroy()
    return 1


def _start(tk, start, maat, extra):
    """In een nieuw venster van de juiste maat; lukt dat niet, dan in de terminal waar we al in zitten."""
    opdracht = _opdracht(start, maat, extra)
    if linux.open_terminal(maat, opdracht, linux.PAKKET.parent):
        return 0
    if sys.stdin and sys.stdin.isatty():
        _in_dit_venster(opdracht)
    return _meld(tk, start.teksten["geen_terminal"])


def _tkinter():
    """tkinter, als het er is en er een bureaublad is om het op te tonen."""
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return None
    try:
        import tkinter as tk
        from tkinter import font
        w = tk.Tk()
        try:
            font.nametofont("TkDefaultFont", root=w).actual("family")    # zonder één lettertype op de computer kan er geen venster komen
        finally:
            w.destroy()
        return tk
    except Exception:  # noqa: BLE001 (niet geïnstalleerd, of het scherm wil niet: dan de tekst)
        return None


# ---- als tekst in de terminal -------------------------------------------------------------
def _nummer(vraag, aantal):
    """Het gekozen nummer vanaf 1, of None bij Enter, een ander teken of Ctrl+C."""
    try:
        antwoord = input(vraag).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return int(antwoord) if antwoord.isdecimal() and 1 <= int(antwoord) <= aantal else None


def _lijst(titel, regels):
    print(f"\n{titel}\n")
    for n, r in enumerate(regels, 1):
        print(f"  {n}. {r}")
    print()


def als_tekst(start, bericht=""):
    """Dezelfde keuzes als het venster. Geeft de extra argumenten om mee te starten, of None."""
    t = {k: _knopnaam(v)[0] for k, v in start.teksten.items()}
    if bericht:
        print(f"\n{bericht}")
    while True:
        _lijst(f"{NAAM}: {t['motto']}", [t["start"], t["toetsen"], t["ouder"], *(f"{i['naam']}: {start.gekozen[i['id']]['naam']}" for i in start.instellingen),
                                         t["standaard"], t["sluiten"]])
        n = _nummer(t["kies"], len(start.instellingen) + 5)
        if n in (1, 2, 3):
            return ((), ("--toets",), ("--ouder",))[n - 1]
        if n is None or n == len(start.instellingen) + 5:
            return None
        if n == len(start.instellingen) + 4:
            start.standaard()
            start.bewaar()
            continue
        i = start.instellingen[n - 4]
        _lijst(i["naam"], [*(k["naam"] for k in i["keuzes"]), t["terug"]])
        keuze = _nummer(t["kies"], len(i["keuzes"]))
        if keuze:
            start.kies(i["id"], i["keuzes"][keuze - 1])


def als_beheerder(start):
    """Alleen het wachtwoord: als beheerder oefenen zou de gegevens van een andere gebruiker openen."""
    t = {k: _knopnaam(v)[0] for k, v in start.teksten.items()}
    wie = accounts()
    print(f"\n{t['beheerder_titel']}\n\n{t['beheerder_uitleg'] if wie else t['geen_gegevens']}")
    if not wie:
        return 1
    _lijst(t["account"], [*(f"{naam}: {t['wis'].lower()}" for naam, _ in wie), t["sluiten"]])
    n = _nummer(t["kies"], len(wie))
    if n is None:
        print(t["niets_veranderd"])
        return 1
    code = subprocess.run([sys.executable, PROGRAMMA, "--wachtwoord-wissen", str(wie[n - 1][1])]).returncode     # het programma wist zelf, en zegt zelf wat er gebeurde
    print(f"\n{t['beheerder_tip']}")
    return code


def main(extra=()):
    """extra = meteen starten met deze argumenten (bv. --toets), zonder iets te vragen."""
    start = Start()
    if beheerder.is_beheerder():
        return als_beheerder(start)
    tk = _tkinter()
    if extra:
        return _start(tk, start, start.maat(_scherm(tk)), extra)
    bericht = start.teksten["in_menu"] if linux.in_menu_bij_start() else ""
    if tk:
        venster = Venster(tk, start, bericht)
        venster.wortel.mainloop()
        return _start(tk, start, *venster.doe) if venster.doe else 0
    if not (sys.stdin and sys.stdin.isatty()):        # vanuit het menu, zonder tkinter: de keuzes in een terminal
        return 0 if linux.open_terminal(KLEIN, [sys.executable, PROGRAMMA, "--startvenster"], linux.PAKKET.parent) else 1
    doe = als_tekst(start, bericht)
    if doe is not None:
        _in_dit_venster(_opdracht(start, start.maat(), doe))
    return 0


def _scherm(tk):
    if not tk:
        return None
    wortel = tk.Tk()
    wortel.withdraw()
    schaal = max(1.0, wortel.winfo_fpixels("1i") / 96)
    maat = wortel.winfo_screenwidth() / schaal, wortel.winfo_screenheight() / schaal
    wortel.destroy()
    return maat
