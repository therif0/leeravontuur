# Bouwt het startvenster met de C#-compiler die in elke Windows zit. Gebruik: startvenster\bouwen.ps1 PAD\Zevenmijl.exe
param([Parameter(Mandatory)][string]$Uit)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot
$inhoud = Join-Path $repo "leeravontuur\inhoud"
$icoon = Join-Path $inhoud "icoon\zevenmijl"
$momenten = Get-ChildItem (Join-Path $inhoud "startvenster") -Filter *.png | ForEach-Object { "/resource:$($_.FullName),$($_.Name)" }
$versie = (Select-String -Path (Join-Path $repo "leeravontuur\__init__.py") -Pattern '^VERSIE = "(.+)"').Matches[0].Groups[1].Value
$versiebestand = Join-Path ([IO.Path]::GetTempPath()) "ZevenmijlVersie.cs"
Set-Content $versiebestand "[assembly: System.Reflection.AssemblyInformationalVersion(`"$versie`")]"      # staat onderaan in het venster
$csc = Join-Path $env:windir "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $csc /nologo /target:winexe /platform:anycpu /optimize+ /warnaserror+ /codepage:65001 "/out:$Uit" `
    "/win32icon:$icoon.ico" "/win32manifest:$PSScriptRoot\Zevenmijl.manifest" `
    "/resource:$inhoud\startvenster.json,startvenster.json" $momenten `
    /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll "$PSScriptRoot\Zevenmijl.cs" $versiebestand
if ($LASTEXITCODE -ne 0) { throw "Het startvenster bouwen lukt niet." }
