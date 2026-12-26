# Proef op een echte Windows: de vensters tekenen, op Start klikken en zien dat Zevenmijl echt opent.
# Gebruik: startvenster\proef.ps1 MAP_VAN_DE_BUNDEL MAP_VOOR_DE_BEELDEN
param([Parameter(Mandatory)][string]$Bundel, [Parameter(Mandatory)][string]$Uit)
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force $Uit | Out-Null
$Bundel, $Uit = (Resolve-Path $Bundel).Path, (Resolve-Path $Uit).Path
$gegevens = Join-Path ([IO.Path]::GetTempPath()) ("startvenster-" + [guid]::NewGuid())
$env:LEERAVONTUUR_DATA = $gegevens
$venster, $programma = (Join-Path $Bundel "Zevenmijl.exe"), (Join-Path $Bundel "zevenmijl-terminal.exe")

function Schermfoto($naam) {
    Add-Type -AssemblyName System.Drawing, System.Windows.Forms
    try {
        $maat = [Windows.Forms.Screen]::PrimaryScreen.Bounds
        $beeld = New-Object Drawing.Bitmap $maat.Width, $maat.Height
        [Drawing.Graphics]::FromImage($beeld).CopyFromScreen($maat.Location, [Drawing.Point]::Empty, $maat.Size)
        $beeld.Save((Join-Path $Uit "$naam.png"))
    } catch { Write-Host "Geen schermfoto: $_" }     # een beeld is hulp, geen bewijs
}

function Wacht($tekst, $seconden, $klaar) {
    for ($i = 0; $i -lt $seconden * 4; $i++) {
        $uitkomst = & $klaar
        if ($uitkomst) { return $uitkomst }
        Start-Sleep -Milliseconds 250
    }
    Schermfoto "mislukt"
    throw "Startvenster: $tekst lukt niet binnen $seconden seconden."
}

# 1. Het kind heeft een gewone account en oefent daar; deze proef draait als beheerder, op een andere account
$kind, $geheim = "zmproef", ("Zm1!" + [guid]::NewGuid().ToString("N").Substring(0, 10))
$python = (Get-Command python).Source
$accounts = (Resolve-Path "tools\startvenster_accounts.py").Path
$inlog = New-Object Management.Automation.PSCredential ".\$kind", (ConvertTo-SecureString $geheim -AsPlainText -Force)
function AlsKind($bestand, $argumenten) {
    $verslag = Join-Path $Uit "account-kind.txt"
    $p = Start-Process $bestand $argumenten -Credential $inlog -LoadUserProfile -WorkingDirectory $env:PUBLIC -PassThru -Wait `
        -RedirectStandardOutput $verslag -RedirectStandardError "$verslag.fout"
    Get-Content $verslag, "$verslag.fout" | Write-Host
    if ($p.ExitCode -ne 0) { throw "Als kind lukt niet: $argumenten (code $($p.ExitCode))." }
}
net user $kind $geheim /add | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Een gewone account maken lukt niet." }
AlsKind "$env:windir\System32\cmd.exe" "/c exit 0"      # de eerste keer aanmelden maakt de map van de account
$sid = (New-Object Security.Principal.NTAccount $kind).Translate([Security.Principal.SecurityIdentifier]).Value
$thuis = (Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\$sid").ProfileImagePath
$vanKind = Join-Path $thuis "AppData\Roaming\Leeravontuur"
AlsKind $python "`"$accounts`" kind-maakt `"$vanKind`""

# 2. Elk venster als beeld, en elke opdracht: kent het programma die argumenten?
$p = Start-Process $venster "--proef", "`"$Uit`"" -PassThru
if (-not $p.WaitForExit(60000)) { $p.Kill(); throw "Startvenster: de proef stopt niet." }
if ($p.ExitCode -ne 0) { throw "Startvenster: de proef geeft code $($p.ExitCode)." }
python tools/startvenster_opdrachten.py (Join-Path $Uit "opdrachten.txt")
if ($LASTEXITCODE -ne 0) { throw "Startvenster: een opdracht klopt niet." }

# 3. De ouder vindt de gegevens van het kind, en wist het wachtwoord; het kind kan daarna gewoon verder
$gevonden = Get-Content (Join-Path $Uit "accounts.txt")
if (-not ($gevonden -contains "$(Split-Path $thuis -Leaf)`t$vanKind")) { throw "Het startvenster vindt de gegevens van het kind niet: $gevonden" }
python $accounts beheerder-wist $vanKind
if ($LASTEXITCODE -ne 0) { throw "Het wachtwoord van een andere account wissen lukt niet." }
AlsKind $python "`"$accounts`" kind-kijkt `"$vanKind`""
net user $kind /delete | Out-Null

# 4. Wissen kan alleen als beheerder na de vraag van Windows (hier stelt Windows die vraag niet)
& $programma --wachtwoord-wissen $gegevens
if ($LASTEXITCODE -ne 5) { throw "Het wachtwoord wissen zonder toestemming geeft code $LASTEXITCODE in plaats van 5." }

# 5. Echt klikken op Start
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$p = Start-Process $venster -PassThru
$boom = [Windows.Automation.TreeScope]
function Zoek($soort, $waarde) { New-Object Windows.Automation.PropertyCondition $soort, $waarde }
$knop = Wacht "de knop Start vinden" 30 {
    $w = [Windows.Automation.AutomationElement]::RootElement.FindFirst($boom::Children, (Zoek ([Windows.Automation.AutomationElement]::ProcessIdProperty) $p.Id))
    if ($w) { $w.FindFirst($boom::Descendants, (Zoek ([Windows.Automation.AutomationElement]::NameProperty) "Start")) }
}
Schermfoto "startvenster"
$knop.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
try {
    Wacht "Zevenmijl openen" 60 { (Get-Process zevenmijl-terminal -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $gegevens "leeravontuur.db")) } | Out-Null
    Start-Sleep 3
    Schermfoto "zevenmijl"
    if (-not (Get-Process zevenmijl-terminal -ErrorAction SilentlyContinue)) { throw "Zevenmijl stopte meteen weer." }
    if (-not $p.HasExited) { throw "Het startvenster bleef openstaan." }
} finally {
    Get-Process zevenmijl-terminal -ErrorAction SilentlyContinue | Where-Object Path -eq $programma | Stop-Process -Force
}
Write-Host "Het startvenster werkt."
exit 0     # anders blijft de code 5 van stap 4 staan, en keurt GitHub de hele stap af
