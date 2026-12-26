# Bouwt het startvenster met de C#-compiler die in elke Windows zit. Gebruik: startvenster\bouwen.ps1 PAD\Zevenmijl.exe
param([Parameter(Mandatory)][string]$Uit)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot
$inhoud = Join-Path $repo "leeravontuur\inhoud"
$icoon = Join-Path $inhoud "icoon\zevenmijl"
$csc = Join-Path $env:windir "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $csc /nologo /target:winexe /platform:anycpu /optimize+ /warnaserror+ /codepage:65001 "/out:$Uit" `
    "/win32icon:$icoon.ico" "/win32manifest:$PSScriptRoot\Zevenmijl.manifest" `
    "/resource:$inhoud\startvenster.json,startvenster.json" "/resource:$icoon.png,zevenmijl.png" `
    /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll "$PSScriptRoot\Zevenmijl.cs"
if ($LASTEXITCODE -ne 0) { throw "Het startvenster bouwen lukt niet." }
