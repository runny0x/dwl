#!/bin/sh
set -eu
CDPATH= cd -P -- "$(dirname -- "$0")"

usage() {
    echo 'Usage: ./install.sh [--build-only] [desktop|laptop]'
}

build_only=no
if [ "${1-}" = --build-only ]; then
    build_only=yes
    shift
fi
if [ "$#" -gt 1 ]; then usage >&2; exit 2; fi
if [ "$#" -eq 0 ]; then
    printf '%s\n' '1) Desktop (bright)' '2) Laptop / T480 (brightnessctl)' 'q) Quit'
    while :; do
        printf 'Machine [1/2/q]: '
        IFS= read -r choice || exit 1
        case "$choice" in
            1|desktop) set -- desktop; break ;;
            2|laptop) set -- laptop; break ;;
            q|Q) exit 0 ;;
        esac
    done
fi
case "$1" in
    desktop) helper=bright; header='/* Desktop */' ;;
    laptop) helper=brightnessctl; header='#define DWL_LAPTOP 1' ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
esac
if [ "$(id -u)" = 0 ]; then
    echo 'Run as a regular user. Only installation needs privileges.' >&2
    exit 1
fi
if [ "$build_only" = no ]; then
    if command -v sudo >/dev/null; then elevate=sudo
    elif command -v doas >/dev/null; then elevate=doas
    else echo 'Install sudo or doas, or use --build-only.' >&2; exit 1
    fi
fi
if ! command -v "$helper" >/dev/null; then
    echo "Warning: $helper is missing from PATH. Brightness keys need it." >&2
fi
printf 'Building dwl (%s)\n' "$1"
make check-deps
tmp=$(mktemp .dwl-profile.XXXXXX)
trap 'rm -f "$tmp"' EXIT
printf '%s\n' "$header" > "$tmp"
mv -f "$tmp" .dwl-profile.h
# GNU make: force only the compositor, keeping generated protocol headers.
make -W dwl.c dwl
[ -x ./dwl ] || exit 1
[ "$build_only" = no ] || exit 0
# Install the exact binary just built, without compiling as root.
"$elevate" make -o dwl install
echo 'Installed. Restart your session manually to use the new build.'
