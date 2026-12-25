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

# 1. Elk venster als beeld, en elke opdracht: kent het programma die argumenten?
$p = Start-Process $venster "--proef", "`"$Uit`"" -PassThru
if (-not $p.WaitForExit(60000)) { $p.Kill(); throw "Startvenster: de proef stopt niet." }
if ($p.ExitCode -ne 0) { throw "Startvenster: de proef geeft code $($p.ExitCode)." }
python tools/startvenster_opdrachten.py (Join-Path $Uit "opdrachten.txt")
if ($LASTEXITCODE -ne 0) { throw "Startvenster: een opdracht klopt niet." }

# 2. Wissen kan alleen als beheerder na de vraag van Windows (hier stelt Windows die vraag niet)
& $programma --wachtwoord-wissen $gegevens
if ($LASTEXITCODE -ne 5) { throw "Het wachtwoord wissen zonder toestemming geeft code $LASTEXITCODE in plaats van 5." }

# 3. Echt klikken op Start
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
