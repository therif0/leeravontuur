#!/bin/sh
# De proef van het startvenster (startvenster_linux.py) op 5 soorten Linux, telkens zonder en met tkinter. Vraagt docker; alles tegelijk.
cd "$(dirname "$0")/.." || exit 1
uit=$(mktemp -d)
proef() {   # naam, image, installeren zonder venster, installeren met venster
    docker run --rm -v "$PWD:/zm:ro" "$2" sh -c "zet() { sh -c \"\$1\" >/tmp/zet 2>&1 || { echo Installeren lukt niet:; tail -5 /tmp/zet; exit 1; }; }
        export PYTHONDONTWRITEBYTECODE=1; zet '$3'; cd /zm; python3 tools/startvenster_linux.py || exit 1
        zet '$4'; python3 tools/startvenster_linux.py >/tmp/uit; cat /tmp/uit; grep -q '^2. met een venster: in orde' /tmp/uit && grep -q '^3.*in orde' /tmp/uit" \
        >"$uit/$1" 2>&1 && echo "in orde" >"$uit/$1.klaar"
}
apt="export DEBIAN_FRONTEND=noninteractive; apt-get update; apt-get install -y --no-install-recommends"
proef ubuntu ubuntu:24.04 "$apt python3 procps" "$apt python3-tk xvfb xterm" &
proef debian debian:12 "$apt python3 procps" "$apt python3-tk xvfb xterm" &
proef fedora fedora:latest "dnf install -y python3 procps-ng util-linux util-linux-script shadow-utils" "dnf install -y python3-tkinter xorg-x11-server-Xvfb xterm" &
proef arch archlinux:latest "pacman -Syu --noconfirm python procps-ng" "pacman -S --noconfirm tk xorg-server-xvfb xterm ttf-dejavu" &
proef opensuse opensuse/tumbleweed "zypper -n install python3 python3-curses procps util-linux shadow" "zypper -n install python3-tk xorg-x11-server-Xvfb xterm dejavu-fonts" &
wait
fout=0
for d in ubuntu debian fedora arch opensuse; do
    [ -f "$uit/$d.klaar" ] || fout=1
    echo "== $d: $(cat "$uit/$d.klaar" 2>/dev/null || echo MISLUKT)"
    cat "$uit/$d"
done
rm -r "$uit"
exit $fout
