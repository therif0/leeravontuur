"""Snelrekenen: een klok die meeloopt, records en een verloop over de dagen."""

import curses
import time

from ...kern import snelrekenen as SR
from .. import indeling as I
from .. import vak
from ..oefenscherm import OefenScherm
from ..scherm import BACKSPACE, ENTER, ENTER_TOETS, ESC, NIETS, TerugNaar, teken_van

VELD = 10   # de breedte van het antwoordvak


class Snelrekenen:
    klok = staticmethod(time.monotonic)  # tests kunnen dit vervangen

    def __init__(self, app):
        self.app = app
        self.s = app.s
        self.o = app.opslag

    def ronde(self, kr, soort, modus):
        """Een ronde van 60 seconden of 20 sommen. Esc of de broodkruimel vragen eerst "Wil je stoppen?" (de klok
        staat dan stil, Scherm.bewaak, #33); na Ja komt eerst de uitslag (met de bonus), ook via de broodkruimel."""
        vorig_record = SR.record(self.o, self.app.kind.id, modus, soort)
        weg = None
        try:
            self.speel(kr, soort, modus)
        except TerugNaar as t:  # Ja op de broodkruimel: eerst de uitslag, dan naar dat menu
            weg = t
        self.s.cursor(False)
        rondes = self.o.sessie_overzicht(self.app.kind.id, modus, SR.vaardigheid(soort))
        if rondes and rondes[-1]["aantal"]:
            ronde = rondes[-1]
            bonussen = SR.beloon(self.o, self.app.kind.id, modus, soort, ronde, vorig_record)
            self.uitslag(kr, modus, soort, ronde, vorig_record, bonussen)
        if weg is not None:
            raise weg

    def speel(self, kr, soort, modus):
        s = self.s
        jaar = self.app.inst.leerjaar_voor("wiskunde")
        zichtbaar = self.app.inst.timer_zichtbaar
        juist = fout = 0
        laatste = ""
        gezicht = "normaal"
        vermijd = set()
        start = self.klok()

        def pauze(seconden):  # de tijd in het kader "Wil je stoppen?" telt niet mee
            nonlocal start
            start += seconden

        with self.app.sessie(modus, SR.vaardigheid(soort), jaar) as ses, \
                s.bewaak(lambda: True, ses, ronde=True, pauze=pauze, klok=self.klok):
            start = self.klok()
            o, v = SR.vraag(soort, jaar, vermijd)
            ses.vraag_getoond()
            buf = ""
            while True:
                verstreken = self.klok() - start
                if modus == "snel60" and verstreken >= SR.SECONDEN:
                    break
                if modus == "snel20" and juist + fout >= SR.SOMMEN:
                    break
                if s.te_klein():
                    continue
                self.teken(kr, v, buf, juist, fout, laatste, gezicht, verstreken, modus, zichtbaar)
                k = s.toets(wacht_ms=200)
                if k in (NIETS, curses.KEY_RESIZE):
                    continue
                if k == ESC:  # al bevestigd in het kader (Scherm.bewaak, #33)
                    break
                if k in ENTER and buf.strip():
                    getal = o.lees_vraag(v, buf)
                    goed = getal is not None and o.nakijken(v, getal)
                    ses.antwoord(v.sleutel, v.tekst + " ?", buf.strip(), goed, None, verwacht=v.verwacht,
                                 vaardigheid=o.id, leerjaar=v.leerjaar)
                    juist += goed
                    fout += not goed
                    laatste = "✔ juist!" if goed else f"✘ {v.tekst} {v.verwacht}"
                    gezicht = "blij" if goed else "oeps"
                    vermijd.add(v.sleutel)
                    o, v = SR.vraag(soort, jaar, vermijd)
                    ses.vraag_getoond()
                    buf = ""
                elif isinstance(k, int):
                    if k in BACKSPACE:
                        buf = buf[:-1]
                    elif (teken_van(k) or "x") in "0123456789,-−/ " and len(buf) < 10:
                        buf += teken_van(k)

    def teken(self, kr, v, buf, juist, fout, laatste, gezicht, verstreken, modus, zichtbaar):
        """Dezelfde vakken als bij een gewone vraag: bovenaan de tijd en de score, dan de som in het midden, rechts het maatje."""
        s = self.s
        s.nieuw(kr, [("Enter", "ok", ENTER_TOETS), ("Esc", "stoppen", ESC)], kader=False)
        ind = I.oefenscherm(*s.maat(), maatje=self.app.inst.avatar)
        r, b = ind.reeks, ind.links
        if modus == "snel60":
            rest = max(0, SR.SECONDEN - int(verstreken))
            balk = "█" * (rest // 3) + "░" * ((SR.SECONDEN - rest) // 3)
            tijd, rol = f"Nog {rest:2d} seconden  {balk}", "accent" if rest > 10 else "fout"
        else:
            tijd, rol = f"Som {juist + fout + 1} van {SR.SOMMEN}", "accent"
            if zichtbaar:
                tijd += f"   ·   {int(verstreken) // 60}:{int(verstreken) % 60:02d}"
        vak.teken(s, r.y, r.x, r.h, r.w, "Snelrekenen")
        s.put(r.y + 1, r.x + I.BINNEN_X, tijd, rol)
        s.put(r.y + 1, r.x + I.BINNEN_X + len(tijd) + 3, f"Juist: {juist}    Fout: {fout}", "")
        vak.teken(s, b.y, b.x, b.h, b.w, "Som")
        y = b.y + b.h // 2 - 2
        for rij in range(y - 1, y + 2):   # de som op een band, in het midden
            s.put(rij, b.x + 2, " " * (b.w - 4), "band")
        x = b.x + (b.w - len(v.tekst) - 2 - VELD - 2) // 2
        s.put(y, x, v.tekst, "vraag")
        s.tekstvak(y, x + len(v.tekst) + 2, buf, VELD, "veld")
        s.put(y + 3, b.x + (b.w - len(laatste)) // 2, laatste, "goed" if laatste.startswith("✔") else "fout")
        if ind.maatje:
            OefenScherm.teken_maatje(self, ind.maatje, None, False, gezicht, "", 0)
        s.cursor(True, y, x + len(v.tekst) + 3 + len(buf))

    def uitslag(self, kr, modus, soort, ronde, vorig_record, bonussen):
        zichtbaar = self.app.inst.timer_zichtbaar
        regels = [(f"Juist: {ronde['juist']} van {ronde['aantal']}", "accent")]
        if zichtbaar:
            regels.append((f"Tijd: {round(ronde['tijd_ms'] / 1000)} seconden", ""))
        for p, reden in bonussen:
            regels.append((f"★ +{p} punten: {reden}", "goed"))
        if vorig_record and not any("record" in r for _, r in bonussen):
            if modus == "snel60":
                regels.append((f"Je record: {vorig_record['juist']} juist in 60 seconden.", "info"))
            elif zichtbaar:
                regels.append((f"Je record: 20 sommen in {round(vorig_record['tijd_ms'] / 1000)} s "
                               f"({vorig_record['juist']} juist).", "info"))
        regels += [("", ""), ("JE LAATSTE RONDES", "accent")]
        verloop = SR.verloop(self.o, self.app.kind.id, modus, soort)
        beste = max(r["juist"] for r in verloop) or 1
        for r in verloop:
            balk = "█" * round(20 * r["juist"] / beste)
            tijd = f"  {round(r['tijd_ms'] / 1000)} s" if zichtbaar and modus == "snel20" else ""
            regels.append((f"  {r['start'][8:10]}/{r['start'][5:7]}  {balk:<20} {r['juist']:2d} juist{tijd}", ""))
        self.s.lezer(kr + ["Uitslag"], regels, [("Enter", "ok", ("ok",))], {k: None for k in (*ENTER, ESC, ("ok",))})

