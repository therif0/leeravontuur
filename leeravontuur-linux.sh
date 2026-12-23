#!/bin/sh
# Leeravontuur starten op Linux: ./leeravontuur-linux.sh (of dubbelklik en kies "uitvoeren in terminal").
cd "$(dirname "$0")" || exit 1
[ -e .git ] && python3 tools/bijwerken.py "$@"   # een kopie van git: eerst de nieuwste versie ophalen
exec python3 leeravontuur.py "$@"
