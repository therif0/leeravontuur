#!/bin/sh
# Leeravontuur Toetsen op Linux: een toets maken met een ID, of als leraar toetsen klaarzetten (dubbelklik, of ./dit-bestand).
exec "$(dirname "$0")/leeravontuur-linux.sh" --toets "$@"
