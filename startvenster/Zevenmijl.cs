// Het startvenster van Zevenmijl voor Windows (startvenster/README.md): het start het gewone programma in een terminal met de juiste maat.
// De instellingen en de teksten staan in leeravontuur/inhoud/startvenster.json, niet hier: een startvenster voor Linux leest hetzelfde bestand.
// C# 5 en .NET Framework 4: de compiler zit in elke Windows, en de ouder hoeft niets te installeren.

using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Zevenmijl")]
[assembly: AssemblyProduct("Zevenmijl")]
[assembly: AssemblyCompany("Solve It Now")]

namespace Zevenmijl
{
    class Keuze
    {
        public string Id, Naam;
        public string[] Argumenten;
        public override string ToString() { return Naam; }
    }

    class Instelling
    {
        public string Id, Naam;
        public bool Geavanceerd;
        public Keuze[] Keuzes;      // de eerste is de standaard
    }

    class Moment
    {
        public int Vanaf;           // het uur
        public string Beeld;
    }

    /// <summary>Wat er te kiezen valt, wat er gekozen is (zevenmijl.ini), en de opdracht die daaruit volgt. Zonder venster.</summary>
    class Start
    {
        public const string Programma = "zevenmijl-terminal.exe";
        public readonly List<Instelling> Instellingen = new List<Instelling>();
        public readonly string AdresVoorwaarden;
        public readonly List<Moment> Momenten = new List<Moment>();
        public readonly Dictionary<string, string> Teksten = new Dictionary<string, string>();
        public readonly Dictionary<string, Keuze> Gekozen = new Dictionary<string, Keuze>();
        readonly string ini;

        public Start(string iniPad)
        {
            ini = iniPad;
            var json = (IDictionary)new JavaScriptSerializer().DeserializeObject(Hulp.Tekst("startvenster.json"));
            foreach (IDictionary i in (IEnumerable)json["instellingen"])
                Instellingen.Add(new Instelling
                {
                    Id = (string)i["id"], Naam = (string)i["naam"], Geavanceerd = (bool)i["geavanceerd"],
                    Keuzes = ((IEnumerable)i["keuzes"]).Cast<IDictionary>().Select(k => new Keuze
                    {
                        Id = (string)k["id"], Naam = (string)k["naam"], Argumenten = ((IEnumerable)k["argumenten"]).Cast<string>().ToArray()
                    }).ToArray()
                });
            AdresVoorwaarden = (string)json["adres_voorwaarden"];
            foreach (IDictionary m in (IEnumerable)json["momenten"]) Momenten.Add(new Moment { Vanaf = (int)m["vanaf"], Beeld = (string)m["beeld"] });
            foreach (DictionaryEntry t in (IDictionary)json["teksten"]) Teksten[(string)t.Key] = (string)t.Value;
            Standaard();
            Lees();
        }

        public void Standaard()
        {
            foreach (var i in Instellingen) Gekozen[i.Id] = i.Keuzes[0];
        }

        /// <summary>Een onbekende of foute regel telt niet: dan blijft de standaard.</summary>
        void Lees()
        {
            try
            {
                if (!File.Exists(ini)) return;
                foreach (var regel in File.ReadAllLines(ini))
                {
                    var delen = regel.Split(new[] { '=' }, 2);
                    var instelling = Instellingen.FirstOrDefault(i => i.Id == delen[0].Trim());
                    if (instelling == null || delen.Length < 2) continue;
                    var keuze = instelling.Keuzes.FirstOrDefault(k => k.Id == delen[1].Trim());
                    if (keuze != null) Gekozen[instelling.Id] = keuze;
                }
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }

        public void Bewaar()
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(ini));
                File.WriteAllLines(ini, new[] { "[start]" }.Concat(Instellingen.Select(i => i.Id + " = " + Gekozen[i.Id].Id)));
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }

        /// <summary>De maat van het venster: gekozen, of de grootste die op het scherm past (hoogte en breedte zonder schaling).</summary>
        public string Maat(Size scherm)
        {
            var id = Gekozen["venster"].Id;
            return id != "automatisch" ? id : scherm.Width >= 1180 && scherm.Height >= 840 ? "120x40" : "120x30";
        }

        /// <summary>(het bestand, de argumenten) om te starten. wt = Windows Terminal, of niets: dan het klassieke venster.</summary>
        public KeyValuePair<string, string> Opdracht(string map, Size scherm, string wt, params string[] extra)
        {
            var maat = Maat(scherm);
            var args = Instellingen.Where(i => i.Id != "venster").SelectMany(i => Gekozen[i.Id].Argumenten).Concat(extra).ToList();
            var exe = Path.Combine(map, Programma);
            if (wt != null && Gekozen["terminal"].Id == "automatisch")
                return new KeyValuePair<string, string>(wt, "-w -1 --size " + maat.Replace('x', ',') + " new-tab --title Zevenmijl "
                    + Samen(new[] { exe }.Concat(args)).Replace(";", "\\;"));
            args.InsertRange(0, new[] { "--venster", maat });
            return new KeyValuePair<string, string>("conhost.exe", Samen(new[] { exe }.Concat(args)));
        }

        static string Samen(IEnumerable<string> delen)
        {
            return string.Join(" ", delen.Select(d => d.Contains(" ") ? "\"" + d + "\"" : d));
        }
    }

    static class Hulp
    {
        static Stream Bron(string naam) { return Assembly.GetExecutingAssembly().GetManifestResourceStream(naam); }

        public static string Tekst(string naam)
        {
            using (var r = new StreamReader(Bron(naam), Encoding.UTF8)) return r.ReadToEnd();
        }

        public static Image Beeld(string naam) { return Image.FromStream(Bron(naam)); }

        /// <summary>Windows Terminal, als die er is en --size kent (vanaf 1.17), anders niets.</summary>
        public static string WindowsTerminal()
        {
            try
            {
                var wt = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Microsoft\WindowsApps\wt.exe");
                using (var k = Registry.CurrentUser.OpenSubKey(
                    @"Software\Classes\Local Settings\Software\Microsoft\Windows\CurrentVersion\AppModel\Repository\Packages"))
                    return k != null && k.GetSubKeyNames().Any(KentMaat) && Bestaat(wt) ? wt : null;
            }
            catch (Exception) { return null; }     // lezen mag nooit in de weg staan: dan het klassieke venster
        }

        /// <summary>Microsoft.WindowsTerminal_1.21.2361.0_x64__8wekyb3d8bbwe</summary>
        public static bool KentMaat(string pakket)
        {
            Version v;
            var delen = pakket.Split('_');
            return delen[0] == "Microsoft.WindowsTerminal" && delen.Length > 1 && Version.TryParse(delen[1], out v) && v >= new Version(1, 17);
        }

        static bool Bestaat(string wt)     // een alias van de Store: File.Exists ziet hem niet altijd
        {
            return Directory.GetFiles(Path.GetDirectoryName(wt), "wt.exe").Length > 0;
        }

        public static string DataMap()
        {
            var eigen = Environment.GetEnvironmentVariable("LEERAVONTUUR_DATA");
            return !string.IsNullOrEmpty(eigen) ? eigen
                : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Leeravontuur");
        }

        /// <summary>De gegevens van elke gebruiker van deze computer: een beheerder is soms een andere account dan die van het gezin.</summary>
        public static List<Keuze> Accounts()
        {
            var mappen = new List<string> { DataMap() };
            using (var lijst = Registry.LocalMachine.OpenSubKey(@"SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList"))
                if (lijst != null)
                    foreach (var sid in lijst.GetSubKeyNames())
                        using (var k = lijst.OpenSubKey(sid))
                        {
                            var thuis = k.GetValue("ProfileImagePath") as string;
                            if (thuis != null) mappen.Add(Path.Combine(thuis, @"AppData\Roaming\Leeravontuur"));
                        }
            return mappen.Distinct(StringComparer.OrdinalIgnoreCase).Where(m => File.Exists(Path.Combine(m, "leeravontuur.db")))
                .Select(m => new Keuze { Id = m, Naam = Naam(m) }).ToList();
        }

        static string Naam(string map)     // C:\Users\Mila\AppData\Roaming\Leeravontuur
        {
            var delen = map.Split('\\');
            return delen.Length > 4 && delen[delen.Length - 3] == "AppData" ? delen[delen.Length - 4] : map;
        }

        [DllImport("advapi32.dll", SetLastError = true)]
        static extern bool OpenProcessToken(IntPtr proces, uint rechten, out IntPtr token);
        [DllImport("advapi32.dll", SetLastError = true)]
        static extern bool GetTokenInformation(IntPtr token, int soort, out int waarde, int lengte, out int nodig);
        [DllImport("kernel32.dll")]
        static extern IntPtr GetCurrentProcess();
        [DllImport("kernel32.dll")]
        static extern bool CloseHandle(IntPtr greep);

        /// <summary>Startte iemand dit venster met "Als administrator uitvoeren"? Zoals kern/beheerder.py, dat het zelf nog eens nakijkt.</summary>
        public static bool AlsBeheerder()
        {
            IntPtr token;
            int soort, nodig;
            if (!OpenProcessToken(GetCurrentProcess(), 8, out token)) return false;     // 8 = TOKEN_QUERY
            try { return GetTokenInformation(token, 18, out soort, 4, out nodig) && soort == 2; }     // 18 = het soort rechten, 2 = na de vraag van Windows
            finally { CloseHandle(token); }
        }
    }

    /// <summary>De kleuren van het ontwerp (werk/startvenster.md; Linux gebruikt dezelfde), of die van Windows bij hoog contrast.</summary>
    static class Kleur
    {
        static readonly bool contrast = SystemInformation.HighContrast;
        public static readonly Color Achter = Kies(0x1e1e1e, SystemColors.Control), Vak = Kies(0x303030, SystemColors.Control), VakOp = Kies(0x454545, SystemColors.Control),
            Tekst = Kies(0xf0f0f0, SystemColors.ControlText), Zacht = Kies(0xc8c8c8, SystemColors.ControlText), Goud = Kies(0xffd700, SystemColors.Control),
            GoudOp = Kies(0xffe97a, SystemColors.Control), OpGoud = Kies(0x1e1e1e, SystemColors.ControlText), Rand = Kies(0x8a8a8a, SystemColors.ControlText),
            Ring = Kies(0xffffff, SystemColors.Highlight), Gekozen = Kies(0xffd700, SystemColors.Highlight), OpGekozen = Kies(0x1e1e1e, SystemColors.HighlightText);

        static Color Kies(int rgb, Color windows) { return contrast ? windows : Color.FromArgb(0xff << 24 | rgb); }
    }

    /// <summary>De letter met het streepje eronder is altijd te zien, en de ring zegt wat gekozen is: zo tekent Windows er niets bij.</summary>
    class Knop : Button
    {
        readonly Color gewoon, muisErop;

        public Knop(Color gewoon, Color muisErop)
        {
            this.gewoon = gewoon;
            this.muisErop = muisErop;
            FlatStyle = FlatStyle.Flat;
            FlatAppearance.BorderSize = 0;
            Kleurt(gewoon);
        }

        void Kleurt(Color kleur) { BackColor = FlatAppearance.MouseOverBackColor = FlatAppearance.MouseDownBackColor = kleur; }

        protected override void OnMouseEnter(EventArgs e) { Kleurt(muisErop); base.OnMouseEnter(e); }
        protected override void OnMouseLeave(EventArgs e) { Kleurt(gewoon); base.OnMouseLeave(e); }
        protected override bool ShowFocusCues { get { return false; } }
        protected override bool ShowKeyboardCues { get { return true; } }
        public override void NotifyDefault(bool value) { }      // geen dikkere rand
    }

    /// <summary>Een knop die eruitziet als een link. Ze tekent haar tekst zelf: een gewone knop heeft daar in zo'n klein vak geen plaats voor.</summary>
    class LinkKnop : Knop
    {
        public LinkKnop() : base(Kleur.Achter, Kleur.Achter) { }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.Clear(BackColor);
            TextRenderer.DrawText(e.Graphics, Text.Replace("&", ""), Font, ClientRectangle, ForeColor,
                TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPrefix | TextFormatFlags.NoClipping | TextFormatFlags.SingleLine);
        }
    }

    /// <summary>Een keuzelijst in de kleuren van het venster: Windows tekent de pijl anders in lichtgrijs.</summary>
    class Keuzelijst : ComboBox
    {
        public Keuzelijst()
        {
            DropDownStyle = ComboBoxStyle.DropDownList;
            DrawMode = DrawMode.OwnerDrawFixed;
            FlatStyle = FlatStyle.Flat;
            BackColor = Kleur.Vak;
            ForeColor = Kleur.Tekst;
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true);
        }

        void Regel(Graphics g, string tekst, Rectangle vak, Color kleur, Color achter)
        {
            using (var kwast = new SolidBrush(achter)) g.FillRectangle(kwast, vak);
            vak.X += Font.Height / 4;
            TextRenderer.DrawText(g, tekst, Font, vak, kleur, TextFormatFlags.Left | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPrefix);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            Regel(e.Graphics, Text, ClientRectangle, Kleur.Tekst, Kleur.Vak);
            var pijl = Font.Height;
            int x = Width - pijl, midden = x + pijl / 2, y = Height / 2, p = pijl / 4;
            using (var lijn = new Pen(Kleur.Rand)) e.Graphics.DrawLine(lijn, x, 0, x, Height);
            using (var kwast = new SolidBrush(Kleur.Tekst))
                e.Graphics.FillPolygon(kwast, new[] { new Point(midden - p, y - p / 2), new Point(midden + p + 1, y - p / 2), new Point(midden, y + p / 2 + 1) });
        }

        protected override void OnDrawItem(DrawItemEventArgs e)
        {
            if (e.Index < 0) return;
            var gekozen = (e.State & DrawItemState.Selected) != 0;
            Regel(e.Graphics, Items[e.Index].ToString(), e.Bounds, gekozen ? Kleur.OpGekozen : Kleur.Tekst, gekozen ? Kleur.Gekozen : Kleur.Vak);
        }

        protected override void OnSelectedIndexChanged(EventArgs e) { base.OnSelectedIndexChanged(e); Invalidate(); }
    }

    /// <summary>Een knop of een lijst met een dunne rand, een donkere spleet, en een witte ring als ze gekozen is met het toetsenbord.</summary>
    class Ring : Panel
    {
        readonly int dik, spleet;
        readonly Color rand;

        public Ring(Control ding, Rectangle plaats, int dik, int spleet, Color rand)
        {
            this.dik = dik;
            this.spleet = spleet;
            this.rand = rand;
            Bounds = plaats;
            BackColor = Kleur.Achter;
            var ruim = dik + spleet + 1;
            ding.Bounds = new Rectangle(ruim, ruim, Width - 2 * ruim, Height - 2 * ruim);
            Controls.Add(ding);
            ding.Top = (Height - ding.Height) / 2;          // een lijst kiest haar hoogte zelf
            ding.GotFocus += (s, e) => Invalidate();
            ding.LostFocus += (s, e) => Invalidate();
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            Vul(e.Graphics, Controls[0].Focused ? Kleur.Ring : Kleur.Achter, 0);
            Vul(e.Graphics, Kleur.Achter, dik);
            Vul(e.Graphics, rand, dik + spleet);
            Vul(e.Graphics, Controls[0].BackColor, dik + spleet + 1);      // een lijst is soms een beeldpunt lager dan haar vak
        }

        void Vul(Graphics g, Color kleur, int in_)
        {
            using (var kwast = new SolidBrush(kleur)) g.FillRectangle(kwast, in_, in_, Width - 2 * in_, Height - 2 * in_);
        }
    }

    class Venster : Form
    {
        // het ontwerp, in beeldpunten bij 100 %
        const int Links = 440, Rechts = 430, Marge = 28, Onder = 12, Blok = 4, RingDik = 3, Spleet = 2, Ruim = RingDik + Spleet;
        const int HoogStart = 54, HoogKnop = 38, HoogLijst = 32, HoogLink = 19, Woord = 76, WoordAccount = 138, Tussen = 4;
        const int Groot = 21, Titel = 19, Gewone = 15, Fijn = 13;       // letters
        readonly Start start;
        readonly string map;
        readonly float schaal;
        readonly Panel meer = new Panel();
        readonly Dictionary<string, ComboBox> lijsten = new Dictionary<string, ComboBox>();
        Button geavanceerd;
        int y;                                                          // tot waar de linkerkolom al vol is

        public Venster(Start start, string map, bool beheerder, List<Keuze> accounts, float schaal = 0, int uur = -1)
        {
            this.start = start;
            this.map = map;
            using (var g = Graphics.FromHwnd(IntPtr.Zero)) this.schaal = schaal > 0 ? schaal : Math.Max(1, g.DpiX / 96);
            AutoScaleMode = AutoScaleMode.None;                         // Px rekent alles om
            Text = "Zevenmijl";
            Font = Letter(Gewone);
            BackColor = Kleur.Achter;
            ForeColor = Kleur.Tekst;
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }
            Beeld(uur < 0 ? DateTime.Now.Hour : uur);
            y += Px(Onder);
            if (beheerder) Beheerder(accounts); else Gewoon();
            var voet = Regel(Application.ProductVersion + " · © Solve It Now", Fijn, Kleur.Zacht);
            voet.Top = y + Px(7);
            if (!beheerder) Link(voet);
            ClientSize = new Size(Px(Links), voet.Bottom + Px(Onder));
            meer.Bounds = new Rectangle(Px(Links), meer.Top, Px(Rechts), ClientSize.Height - meer.Top);
        }

        int Px(double n) { return (int)Math.Round(n * schaal); }

        Font Letter(int grootte, bool vet = false) { return new Font("Segoe UI", Px(grootte), vet ? FontStyle.Bold : FontStyle.Regular, GraphicsUnit.Pixel); }

        /// <summary>Hele blokjes, bij elke vergroting. Het beeld is breed genoeg voor het open venster, en wordt rechts afgeknipt.</summary>
        void Beeld(int uur)
        {
            var nu = start.Momenten.Last(m => m.Vanaf <= uur);
            var blok = Px(Blok);
            using (var klein = new Bitmap(Hulp.Beeld(nu.Beeld + ".png")))
            {
                var groot = new Bitmap(Math.Max(klein.Width * blok, Px(Links + Rechts)), klein.Height * blok);
                using (var g = Graphics.FromImage(groot))
                    for (var x = 0; x * blok < groot.Width; x++)        // bij 110 of 130 % is het net te smal: dan de laatste rij blokjes nog eens
                        for (var h = 0; h < klein.Height; h++)
                            using (var kwast = new SolidBrush(klein.GetPixel(Math.Min(x, klein.Width - 1), h))) g.FillRectangle(kwast, x * blok, h * blok, blok, blok);
                Controls.Add(new PictureBox { Image = groot, Size = groot.Size, AccessibleName = "Zevenmijl", AccessibleRole = AccessibleRole.Graphic });
                y = meer.Top = groot.Height;
            }
        }

        /// <summary>Een regel tekst in de linkerkolom, op de plaats waar die nu is.</summary>
        Label Regel(string tekst, int letter, Color kleur, bool vet = false)
        {
            var l = new Label { Text = tekst, Font = Letter(letter, vet), ForeColor = kleur, UseMnemonic = false, UseCompatibleTextRendering = false };
            var breed = Px(Links - 2 * Marge);
            var hoog = TextRenderer.MeasureText(tekst, l.Font, new Size(breed, 0), TextFormatFlags.WordBreak | TextFormatFlags.NoPrefix).Height;
            l.Bounds = new Rectangle(Px(Marge) - 3, y, breed + 6, hoog);     // Windows laat links van de tekst 3 beeldpunten vrij
            Controls.Add(l);
            return l;
        }

        /// <summary>Niet als beheerder: dan zou de browser ook met die rechten opengaan. Als laatste gemaakt: dan komt Tab er ook als laatste.</summary>
        void Link(Label voet)
        {
            var tekst = start.Teksten["voorwaarden"];
            var b = new LinkKnop { Text = tekst, Font = new Font(Letter(Fijn), FontStyle.Underline), ForeColor = Kleur.Tekst, Cursor = Cursors.Hand,
                AccessibleRole = AccessibleRole.Link };
            b.Click += (s, e) =>
            {
                try { Process.Start(start.AdresVoorwaarden); }
                catch (Exception) { voet.Text = start.AdresVoorwaarden; b.Parent.Visible = false; }      // geen browser: dan toch het adres
            };
            voet.Width /= 2;                                             // anders ligt het versienummer over de link
            var breed = TextRenderer.MeasureText(tekst.Replace("&", ""), b.Font).Width / schaal + 4;
            Zet(b, this, Links - Marge - breed, voet.Top + voet.Height / 2 - Px(Vol(HoogLink) / 2.0), breed, HoogLink, Kleur.Achter);
        }

        /// <summary>x en breed zijn die van het ding zelf; de ring komt eromheen.</summary>
        T Zet<T>(T ding, Control waar, double x, int boven, double breed, int hoog, Color rand) where T : Control
        {
            waar.Controls.Add(new Ring(ding, new Rectangle(Px(x - Ruim), boven, Px(x + breed + Ruim) - Px(x - Ruim), Px(hoog) + 2 * (Px(RingDik) + Px(Spleet))),
                Px(RingDik), Px(Spleet), rand));
            return ding;
        }

        static int Vol(int hoog) { return hoog + 2 * Ruim; }

        Button Knop(string sleutel, Control waar, double x, int boven, double breed, bool groot, EventHandler klik)
        {
            var b = new Knop(groot ? Kleur.Goud : Kleur.Vak, groot ? Kleur.GoudOp : Kleur.VakOp) { Text = start.Teksten[sleutel], ForeColor = groot ? Kleur.OpGoud : Kleur.Tekst };
            if (groot) b.Font = Letter(Groot, true);
            b.Click += klik;
            return Zet(b, waar, x, boven, breed, groot ? HoogStart : HoogKnop, groot ? Kleur.Goud : Kleur.Rand);
        }

        ComboBox Lijst(string naam, IEnumerable<Keuze> keuzes, Keuze gekozen, Control waar, int x, int boven, int breed, int woord)
        {
            waar.Controls.Add(new Label { Text = naam, UseMnemonic = false, TextAlign = ContentAlignment.MiddleLeft,
                Bounds = new Rectangle(Px(x) - 3, boven, Px(woord - Ruim) + 3, Px(Vol(HoogLijst))) });
            var c = new Keuzelijst { AccessibleName = naam, Font = Font, ItemHeight = Px(HoogLijst) - 8 };
            c.Items.AddRange(keuzes.ToArray());
            c.SelectedItem = gekozen;
            return Zet(c, waar, x + woord, boven, breed - woord, HoogLijst, Kleur.Rand);
        }

        void Gewoon()
        {
            const int breed = Links - 2 * Marge;
            y = Regel(start.Teksten["motto"], Gewone, Kleur.Zacht).Bottom + Px(2 * Tussen);
            AcceptButton = Knop("start", this, Marge, y, breed, true, (s, e) => StartNu());
            y += Px(Vol(HoogStart) + Tussen);
            const double half = breed / 2.0 - Ruim;
            Knop("toetsen", this, Marge, y, half, false, (s, e) => StartNu("--toets"));
            Knop("ouder", this, Marge + half + 2 * Ruim, y, half, false, (s, e) => StartNu("--ouder"));
            y += Px(Vol(HoogKnop) + Tussen);
            foreach (var i in start.Instellingen.Where(i => !i.Geavanceerd)) { Instel(i, this, Marge, y, breed); y += Px(Vol(HoogLijst)); }
            y += Px(Tussen);
            geavanceerd = Knop("geavanceerd", this, Marge, y, breed, false, (s, e) => Wissel());
            geavanceerd.Text += Dicht;
            y += Px(Vol(HoogKnop));

            const int rechts = Rechts - Marge - Ruim;
            var r = Px(Onder);
            foreach (var i in start.Instellingen.Where(i => i.Geavanceerd)) { Instel(i, meer, Ruim, r, rechts); r += Px(Vol(HoogLijst)); }
            Knop("standaard", meer, Ruim, r + Px(6), rechts, false, (s, e) =>
            {
                start.Standaard();
                foreach (var l in lijsten) l.Value.SelectedItem = start.Gekozen[l.Key];
            });
            meer.Visible = false;
            Controls.Add(meer);
        }

        const string Dicht = "  ›", Open = "  ‹";       // waar Geavanceerd heen gaat

        /// <summary>Geavanceerd gaat naar rechts open: naar onder past het niet op een kleine laptop.</summary>
        public void Wissel()
        {
            var open = !meer.Visible;
            if (!open && meer.ContainsFocus) geavanceerd.Focus();
            meer.Visible = open;
            geavanceerd.Text = start.Teksten["geavanceerd"] + (open ? Open : Dicht);
            ClientSize = new Size(Px(open ? Links + Rechts : Links), ClientSize.Height);
            var vrij = Screen.FromControl(this).WorkingArea;
            Left = Math.Max(vrij.Left, Math.Min(Left, vrij.Right - Width));      // helemaal op het scherm houden
        }

        void Instel(Instelling i, Control waar, int x, int boven, int breed)
        {
            var c = Lijst(i.Naam, i.Keuzes, start.Gekozen[i.Id], waar, x, boven, breed, Woord);
            c.SelectedIndexChanged += (s, e) => { start.Gekozen[i.Id] = (Keuze)c.SelectedItem; start.Bewaar(); };
            lijsten[i.Id] = c;
        }

        protected override bool ProcessDialogKey(Keys toets)
        {
            if (toets != Keys.Escape) return base.ProcessDialogKey(toets);
            Close();
            return true;
        }

        /// <summary>Alleen het wachtwoord: als beheerder oefenen zou de gegevens van een andere gebruiker openen.</summary>
        void Beheerder(List<Keuze> accounts)
        {
            const int breed = Links - 2 * Marge;
            y = Regel(start.Teksten["beheerder_titel"], Titel, Kleur.Tekst, true).Bottom + Px(Tussen);
            var uitleg = Regel(start.Teksten[accounts.Count > 0 ? "beheerder_uitleg" : "geen_gegevens"], Gewone, Kleur.Tekst);
            y = uitleg.Bottom + Px(6);
            if (accounts.Count == 0)
            {
                Knop("sluiten", this, Marge, y, breed, false, (s, e) => Close());
                y += Px(Vol(HoogKnop));
                return;
            }
            ComboBox wie = null;
            if (accounts.Count > 1)
            {
                wie = Lijst(start.Teksten["account"], accounts, accounts[0], this, Marge, y, breed, WoordAccount);
                y += Px(Vol(HoogLijst) + Tussen);
            }
            const double wisBreed = (breed + 2 * Ruim) * .66 - 2 * Ruim;
            Button wis = null;
            wis = Knop("wis", this, Marge, y, wisBreed, false, (s, e) =>
            {
                int code;
                uitleg.Text = Wis((wie == null ? accounts[0] : (Keuze)wie.SelectedItem).Id, out code);
                wis.Enabled = code != 0 || wie != null;
            });
            ActiveControl = wis;
            Knop("sluiten", this, Marge + wisBreed + 2 * Ruim, y, breed - wisBreed - 2 * Ruim, false, (s, e) => Close());
            y += Px(Vol(HoogKnop) + Tussen);
            y = Regel(start.Teksten["beheerder_tip"], Fijn, Kleur.Zacht).Bottom;
        }

        /// <summary>Het programma wist zelf, en zegt zelf wat er gebeurde.</summary>
        string Wis(string gegevens, out int code)
        {
            code = 1;
            try
            {
                var info = new ProcessStartInfo(Path.Combine(map, Start.Programma), "--wachtwoord-wissen \"" + gegevens + "\"")
                {
                    UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, StandardOutputEncoding = Encoding.UTF8
                };
                using (var p = Process.Start(info))
                {
                    var tekst = p.StandardOutput.ReadToEnd().Trim();
                    p.WaitForExit();
                    code = p.ExitCode;
                    return tekst.Length > 0 ? tekst : start.Teksten["lukt_niet"];
                }
            }
            catch (Exception) { return start.Teksten["niet_gevonden"]; }
        }

        /// <summary>Het deel van het scherm naast de taakbalk, zonder de schaling van Windows.</summary>
        static Size Scherm()
        {
            using (var g = Graphics.FromHwnd(IntPtr.Zero))
            {
                var vrij = Screen.PrimaryScreen.WorkingArea;
                return new Size((int)(vrij.Width * 96 / g.DpiX), (int)(vrij.Height * 96 / g.DpiY));
            }
        }

        public void StartNu(params string[] extra)
        {
            if (!File.Exists(Path.Combine(map, Start.Programma))) { Meld(start.Teksten["niet_gevonden"]); return; }
            foreach (var wt in new[] { Hulp.WindowsTerminal(), null }.Distinct())      // lukt Windows Terminal niet, dan het klassieke venster
                try
                {
                    var o = start.Opdracht(map, Scherm(), wt, extra);
                    Process.Start(new ProcessStartInfo(o.Key, o.Value) { UseShellExecute = false, WorkingDirectory = map });
                    Close();
                    return;
                }
                catch (System.ComponentModel.Win32Exception) { }
            Meld(start.Teksten["lukt_niet"]);
        }

        void Meld(string tekst) { MessageBox.Show(this, tekst, "Zevenmijl", MessageBoxButtons.OK, MessageBoxIcon.Information); }
    }

    static class Hoofd
    {
        [STAThread]
        static int Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            var map = Path.GetDirectoryName(Application.ExecutablePath);
            var start = new Start(Path.Combine(Hulp.DataMap(), "zevenmijl.ini"));
            if (args.Length == 2 && args[0] == "--proef") { Proef(start, args[1]); return 0; }
            var beheerder = Hulp.AlsBeheerder();
            Application.Run(new Venster(start, map, beheerder, beheerder ? Hulp.Accounts() : null));
            return 0;
        }

        /// <summary>Voor de controle op GitHub (tools/startvenster_proef.py): elk venster als beeld, en de opdracht bij elke keuze.</summary>
        static void Proef(Start start, string uit)
        {
            Directory.CreateDirectory(uit);
            var mila = new List<Keuze> { new Keuze { Id = "a", Naam = "Mila" }, new Keuze { Id = "b", Naam = "Ouders" } };
            foreach (var naam in new[] { "gewoon", "geavanceerd", "geavanceerd-150", "geavanceerd-130", "beheerder", "beheerder-een", "beheerder-leeg" })
                using (var v = new Venster(start, uit, naam.StartsWith("beheerder"), naam == "beheerder" ? mila : mila.Take(naam == "beheerder-een" ? 1 : 0).ToList(),
                    naam.EndsWith("150") ? 1.5f : naam.EndsWith("130") ? 1.3f : 1, naam == "gewoon" ? 7 : naam == "geavanceerd-150" ? 18 : 12))
                {
                    v.Show();
                    if (naam.StartsWith("geavanceerd")) v.Wissel();
                    for (var n = 0; n < 5; n++) { Application.DoEvents(); System.Threading.Thread.Sleep(60); }
                    using (var b = new Bitmap(v.Width, v.Height))
                    {
                        if (Windows()) v.DrawToBitmap(b, new Rectangle(Point.Empty, v.Size));
                        else using (var g = Graphics.FromImage(b)) g.CopyFromScreen(v.PointToScreen(Point.Empty), Point.Empty, v.ClientSize);     // Mono tekent anders alleen de achtergrond
                        b.Save(Path.Combine(uit, naam + ".png"), ImageFormat.Png);
                    }
                    File.AppendAllText(Path.Combine(uit, "vensters.txt"), naam + "\t" + v.Width + "\t" + v.Height + "\n");
                }
            var groot = new Size(1920, 1040);
            var regels = new List<string>();
            foreach (var i in start.Instellingen)
                foreach (var k in i.Keuzes)
                {
                    start.Standaard();
                    start.Gekozen[i.Id] = k;
                    foreach (var wt in new[] { "wt.exe", null })
                    {
                        var o = start.Opdracht(@"C:\Mijn map", groot, wt);
                        regels.Add(i.Id + "\t" + k.Id + "\t" + o.Key + "\t" + o.Value);
                    }
                }
            start.Standaard();
            regels.Add("klein\t\t\t" + start.Opdracht(@"C:\Z;1", new Size(1366, 728), "wt.exe", "--toets").Value);
            regels.Add("wt\t\t\t" + (Hulp.WindowsTerminal() ?? "geen") + " " + Hulp.KentMaat("Microsoft.WindowsTerminal_1.16.10261.0_x64__8wekyb3d8bbwe")
                + " " + Hulp.KentMaat("Microsoft.WindowsTerminal_1.21.2361.0_x64__8wekyb3d8bbwe"));
            regels.Add("beheerder\t\t\t" + (Windows() ? Hulp.AlsBeheerder().ToString() : "-"));
            File.WriteAllLines(Path.Combine(uit, "opdrachten.txt"), regels);
            if (Windows()) File.WriteAllLines(Path.Combine(uit, "accounts.txt"), Hulp.Accounts().Select(k => k.Naam + "\t" + k.Id));
        }

        static bool Windows() { return Environment.OSVersion.Platform == PlatformID.Win32NT; }
    }
}
