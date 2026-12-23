@echo off
rem Leeravontuur starten op Windows: dubbelklik op dit bestand.
cd /d "%~dp0"
set "LEERAVONTUUR_PYTHON=python"
where py >nul 2>nul
if %errorlevel%==0 set "LEERAVONTUUR_PYTHON=py"
rem tussen haakjes leest Windows alles vooraf: het bijwerken mag dit bestand zelf vervangen
(
    if exist ".git\HEAD" %LEERAVONTUUR_PYTHON% tools\bijwerken.py %*
    %LEERAVONTUUR_PYTHON% leeravontuur.py %*
    if errorlevel 9009 echo Python is niet gevonden. Installeer Python 3.10 of nieuwer: zie README.md.
    if errorlevel 1 pause
    exit /b
)
