#!/usr/bin/env python3
"""Install a built dwl and session helpers into an explicit, private prefix."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST = '.dwl-install-manifest.json'
TTY = b'''#!/bin/sh
set -eu
if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}${WAYLAND_SOCKET:-}" ]; then
    echo 'dwl-tty: refusing an existing graphical session' >&2; exit 1
fi
case $(tty 2>/dev/null || :) in
    /dev/tty[0-9]*) ;;
    *) echo 'dwl-tty: start from a separate Linux virtual console' >&2; exit 1 ;;
esac
bindir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
PATH="$bindir:$PATH"
WLR_BACKENDS=drm,libinput
unset DBUS_SESSION_BUS_ADDRESS
export PATH WLR_BACKENDS
umask 077
logdir=${XDG_STATE_HOME:-$HOME/.local/state}/dwl-test
mkdir -p -- "$logdir"
log=$(mktemp "$logdir/session.XXXXXXXX.log")
printf 'dwl-tty: session log: %s\\n' "$log"
printf 'dwl-tty: recovery: switch back to your original VT; exit dwl with Super+Shift+q.\\n'
set +e
"$bindir/dwl-session" >"$log" 2>&1
status=$?
set -e
printf 'dwl-tty: exited %s; log: %s\\n' "$status" "$log"
exit "$status"
'''


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_path(path):
    # This is a preflight, not a defense against concurrent path changes.
    current = Path(path.anchor)
    for component in path.parts[1:]:
        current /= component
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode):
            raise ValueError(f'symlink in target path: {current}')
        if stat.S_ISDIR(info.st_mode):
            if info.st_uid not in (0, os.geteuid()):
                raise ValueError(f'untrusted directory owner: {current}')
            if info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX:
                raise ValueError(f'untrusted writable directory: {current}')


def contents(binary):
    files = {'bin/dwl': (binary.read_bytes(), 0o755), 'bin/dwl-tty': (TTY, 0o755),
             'share/man/man1/dwl.1': ((ROOT / 'dwl.1').read_bytes(), 0o644),
             'share/dwl/foot.ini': ((ROOT / 'config/foot.ini').read_bytes(), 0o644),
             'share/dwl/wall.png': ((ROOT / 'session/wall.png').read_bytes(), 0o644)}
    for source in sorted((ROOT / 'session/bin').iterdir()):
        if source.is_file() and not source.is_symlink():
            files['bin/' + source.name] = (source.read_bytes(), 0o755)
    return files


def read_manifest(prefix):
    path = prefix / MANIFEST
    check_path(path)
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError('manifest is not a regular file')
    data = json.loads(path.read_text())
    def valid_name(name):
        if not isinstance(name, str):
            return False
        parts = name.split('/')
        return (name in ('share/man/man1/dwl.1', 'share/dwl/foot.ini', 'share/dwl/wall.png') or
                (len(parts) == 2 and parts[0] == 'bin' and
                 parts[1] not in ('', '.', '..') and '\x00' not in parts[1]))
    def valid_hash(value):
        return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)
    if not isinstance(data, dict) or not data or not all(valid_name(k) for k in data) or any(
            not (valid_hash(v) or (isinstance(v, dict) and set(v) == {'sha256', 'mode'}
                 and valid_hash(v['sha256']) and type(v['mode']) is int and 0 <= v['mode'] <= 0o7777))
            for v in data.values()):
        raise ValueError('invalid manifest; refusing to act')
    return data


def regular_digest(path):
    check_path(path)
    if not path.exists():
        return None
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f'not a regular file: {path}')
    return {'sha256': digest(path.read_bytes()), 'mode': stat.S_IMODE(path.stat().st_mode)}


def install(prefix, binary):
    files = contents(binary)
    expected = {name: {'sha256': digest(data), 'mode': mode}
                for name, (data, mode) in files.items()}
    check_path(prefix)
    previous = read_manifest(prefix)
    if previous is not None:
        if previous != expected or any(regular_digest(prefix / name) != checksum
                                       for name, checksum in previous.items()):
            raise ValueError('existing installation differs or was modified; refusing to replace')
        print('already installed')
        return
    for name in files:
        path = prefix / name
        check_path(path)
        if path.exists():
            raise ValueError(f'file conflict: {path}')
    created = []
    try:
        for name, (data, mode) in files.items():
            path = prefix / name
            path.parent.mkdir(parents=True, exist_ok=True)
            check_path(path)
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
            created.append(path)
            with os.fdopen(fd, 'wb') as out:
                out.write(data)
            path.chmod(mode)
        manifest = prefix / MANIFEST
        fd = os.open(manifest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        created.append(manifest)
        with os.fdopen(fd, 'w') as out:
            json.dump(expected, out, sort_keys=True)
            out.write('\n')
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    print(f'installed to {prefix}')


def uninstall(prefix):
    check_path(prefix)
    previous = read_manifest(prefix)
    if previous is None:
        print('not installed')
        return
    # Preflight all paths before deleting anything. Modified/missing files remain.
    states = {name: regular_digest(prefix / name) for name in previous}
    retained = []
    for name, checksum in previous.items():
        if states[name] == checksum:
            (prefix / name).unlink()
        elif states[name] is not None:
            retained.append(name)
    (prefix / MANIFEST).unlink()
    if retained:
        print('preserved modified files: ' + ', '.join(retained))
    print('uninstalled (directories left intact)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefix', type=Path, required=True, help='absolute dedicated installation directory')
    sub = parser.add_subparsers(dest='action', required=True)
    add = sub.add_parser('install')
    add.add_argument('--binary', type=Path, default=ROOT / 'dwl')
    sub.add_parser('uninstall')
    args = parser.parse_args()
    if not args.prefix.is_absolute() or '..' in args.prefix.parts or args.prefix == Path('/'):
        parser.error('prefix must be an absolute non-root path without ..')
    try:
        if args.action == 'install':
            install(args.prefix, args.binary)
        else:
            uninstall(args.prefix)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'install: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
