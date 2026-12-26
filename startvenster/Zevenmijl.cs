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

    /// <summary>Wat er te kiezen valt, wat er gekozen is (zevenmijl.ini), en de opdracht die daaruit volgt. Zonder venster.</summary>
    class Start
    {
        public const string Programma = "zevenmijl-terminal.exe";
        public readonly List<Instelling> Instellingen = new List<Instelling>();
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

    class Venster : Form
    {
        static readonly Color Achter = Color.FromArgb(0x1e, 0x1e, 0x1e), Vak = Color.FromArgb(0x30, 0x30, 0x30), Tekst = Color.FromArgb(0xf0, 0xf0, 0xf0),
            Zacht = Color.FromArgb(0xc0, 0xc0, 0xc0), Goud = Color.FromArgb(0xff, 0xd7, 0x00), Rand = Color.FromArgb(0x8a, 0x8a, 0x8a);
        const int Breed = 440, Links = 160;
        readonly Start start;
        readonly string map;
        readonly bool contrast = SystemInformation.HighContrast;      // dan kiest Windows de kleuren
        readonly FlowLayoutPanel kolom = Rij(FlowDirection.TopDown), meer = Rij(FlowDirection.TopDown);
        readonly Dictionary<string, ComboBox> lijsten = new Dictionary<string, ComboBox>();
        readonly CheckBox geavanceerd = new CheckBox();

        public Venster(Start start, string map, bool beheerder, List<Keuze> accounts)
        {
            this.start = start;
            this.map = map;
            SuspendLayout();
            AutoScaleDimensions = new SizeF(96, 96);
            AutoScaleMode = AutoScaleMode.Dpi;
            Text = "Zevenmijl";
            Font = new Font("Segoe UI", 10.5f);
            if (!contrast) { BackColor = Achter; ForeColor = Tekst; }
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            AutoSize = true;
            AutoSizeMode = AutoSizeMode.GrowAndShrink;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }
            kolom.Padding = new Padding(28, 22, 28, 24);
            Controls.Add(kolom);

            var kop = Rij(FlowDirection.LeftToRight);
            kop.Controls.Add(new PictureBox { Image = Hulp.Beeld("zevenmijl.png"), SizeMode = PictureBoxSizeMode.Zoom, Size = new Size(72, 72), Margin = new Padding(0, 0, 16, 0) });
            var naam = Rij(FlowDirection.TopDown);
            naam.Controls.Add(Regel("Zevenmijl", 22, Goud, 0));
            naam.Controls.Add(Regel(start.Teksten["motto"], 10, Zacht, 0));
            kop.Controls.Add(naam);
            kop.Margin = new Padding(0, 0, 0, 18);
            kolom.Controls.Add(kop);
            if (beheerder) Beheerder(accounts); else Gewoon();
            ResumeLayout(true);
        }

        static FlowLayoutPanel Rij(FlowDirection richting)
        {
            return new FlowLayoutPanel { FlowDirection = richting, WrapContents = false, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink, Margin = Padding.Empty };
        }

        Label Regel(string tekst, float grootte, Color kleur, int breed)
        {
            var l = new Label { Text = tekst, AutoSize = true, Font = new Font("Segoe UI", grootte), Margin = new Padding(0, 0, 0, 4), MaximumSize = new Size(breed, 0) };
            if (!contrast) l.ForeColor = kleur;
            return l;
        }

        Button Knop(string tekst, int breed, bool groot, EventHandler klik)
        {
            var b = new Button { Text = tekst, Size = new Size(breed, groot ? 60 : 40), Margin = new Padding(0, 0, 0, 10), FlatStyle = FlatStyle.Flat };
            if (groot) b.Font = new Font("Segoe UI", 16, FontStyle.Bold);
            if (!contrast)
            {
                b.BackColor = groot ? Goud : Vak;
                b.ForeColor = groot ? Achter : Tekst;
                b.FlatAppearance.BorderColor = groot ? Goud : Rand;
            }
            b.Click += klik;
            return b;
        }

        ComboBox Lijst(string naam, IEnumerable<Keuze> keuzes, Keuze gekozen, Control waar)
        {
            var rij = Rij(FlowDirection.LeftToRight);
            rij.Margin = new Padding(0, 4, 0, 4);
            var label = new Label { Text = naam, Size = new Size(Links, 28), TextAlign = ContentAlignment.MiddleLeft, Margin = Padding.Empty };
            rij.Controls.Add(label);
            var c = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = Breed - Links, FlatStyle = FlatStyle.Flat, AccessibleName = naam, Margin = Padding.Empty };
            if (!contrast) { c.BackColor = Vak; c.ForeColor = Tekst; }
            c.Items.AddRange(keuzes.ToArray());
            c.SelectedItem = gekozen;
            rij.Controls.Add(c);
            waar.Controls.Add(rij);
            return c;
        }

        void Gewoon()
        {
            var groot = Knop(start.Teksten["start"], Breed, true, (s, e) => StartNu());
            kolom.Controls.Add(groot);
            AcceptButton = groot;
            var rij = Rij(FlowDirection.LeftToRight);
            var toetsen = Knop(start.Teksten["toetsen"], (Breed - 10) / 2, false, (s, e) => StartNu("--toets"));
            toetsen.Margin = new Padding(0, 0, 10, 10);
            rij.Controls.Add(toetsen);
            rij.Controls.Add(Knop(start.Teksten["ouder"], (Breed - 10) / 2, false, (s, e) => StartNu("--ouder")));
            kolom.Controls.Add(rij);
            foreach (var i in start.Instellingen.Where(i => !i.Geavanceerd)) Instel(i, kolom);

            geavanceerd.Text = start.Teksten["geavanceerd"];
            geavanceerd.AutoSize = true;
            geavanceerd.Margin = new Padding(0, 10, 0, 6);
            geavanceerd.CheckedChanged += (s, e) => { meer.Visible = geavanceerd.Checked; OpHetScherm(); };
            kolom.Controls.Add(geavanceerd);
            foreach (var i in start.Instellingen.Where(i => i.Geavanceerd)) Instel(i, meer);
            var terug = Knop(start.Teksten["standaard"], Breed, false, (s, e) =>
            {
                start.Standaard();
                foreach (var l in lijsten) l.Value.SelectedItem = start.Gekozen[l.Key];
            });
            terug.Margin = new Padding(0, 10, 0, 0);
            meer.Controls.Add(terug);
            meer.Visible = false;
            kolom.Controls.Add(meer);
        }

        /// <summary>Het venster groeide: helemaal op het scherm houden, ook op een kleine laptop.</summary>
        void OpHetScherm()
        {
            PerformLayout();
            var vrij = Screen.FromControl(this).WorkingArea;
            Location = new Point(Left, Math.Max(vrij.Top, Math.Min(Top, vrij.Bottom - Height)));
        }

        void Instel(Instelling i, Control waar)
        {
            var c = Lijst(i.Naam, i.Keuzes, start.Gekozen[i.Id], waar);
            c.SelectedIndexChanged += (s, e) => { start.Gekozen[i.Id] = (Keuze)c.SelectedItem; start.Bewaar(); };
            lijsten[i.Id] = c;
        }

        public void ToonGeavanceerd() { geavanceerd.Checked = true; }

        /// <summary>Alleen het wachtwoord: als beheerder oefenen zou de gegevens van een andere gebruiker openen.</summary>
        void Beheerder(List<Keuze> accounts)
        {
            kolom.Controls.Add(Regel(start.Teksten["beheerder_titel"], 14, Tekst, Breed));
            var uitleg = Regel(start.Teksten[accounts.Count > 0 ? "beheerder_uitleg" : "geen_gegevens"], 10.5f, Tekst, Breed);
            uitleg.Margin = new Padding(0, 0, 0, 14);
            kolom.Controls.Add(uitleg);
            if (accounts.Count > 0)
            {
                var wie = accounts.Count > 1 ? Lijst(start.Teksten["account"], accounts, accounts[0], kolom) : null;
                Button wis = null;
                wis = Knop(start.Teksten["wis"], Breed, true, (s, e) =>
                {
                    int code;
                    uitleg.Text = Wis((wie == null ? accounts[0] : (Keuze)wie.SelectedItem).Id, out code);
                    wis.Enabled = code != 0 || wie != null;
                });
                kolom.Controls.Add(wis);
                kolom.Controls.Add(Regel(start.Teksten["beheerder_tip"], 9.5f, Zacht, Breed));
            }
            var sluit = Knop(start.Teksten["sluiten"], Breed, false, (s, e) => Close());
            sluit.Margin = new Padding(0, 12, 0, 0);
            kolom.Controls.Add(sluit);
            CancelButton = sluit;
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
            foreach (var naam in new[] { "gewoon", "geavanceerd", "beheerder", "beheerder-een", "beheerder-leeg" })
                using (var v = new Venster(start, uit, naam.StartsWith("beheerder"), naam == "beheerder" ? mila : mila.Take(naam == "beheerder-een" ? 1 : 0).ToList()))
                {
                    v.Show();
                    if (naam == "geavanceerd") v.ToonGeavanceerd();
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
