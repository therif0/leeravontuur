#!/bin/sh
# Zevenmijl Toetsen op Linux: een toets maken met een ID, of als ouder of leraar toetsen klaarzetten (dubbelklik, of ./dit-bestand).
exec "$(dirname "$0")/zevenmijl-linux.sh" --toets "$@"
