#!/bin/sh
# Zevenmijl starten op Linux: sh zevenmijl-linux.sh opent het startvenster en zet Zevenmijl in het menu. Met argumenten start het meteen.
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null; then
    echo "Zevenmijl heeft Python 3.10 of nieuwer nodig. Installeer het pakket python3 met het programma voor software van je computer."
    exit 1
fi
if [ -n "$SUDO_UID" ]; then
    export PYTHONDONTWRITEBYTECODE=1             # met sudo: niets achterlaten dat van de beheerder is
elif [ -e .git ]; then
    python3 tools/bijwerken.py "$@"              # een kopie van git: eerst de nieuwste versie ophalen
fi
[ $# -eq 0 ] && set -- --startvenster
exec python3 leeravontuur.py "$@"
