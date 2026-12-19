import os
import pathlib
import stat
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class InstallEntryTests(unittest.TestCase):
    def test_staged_install_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = pathlib.Path(tmp)
            args = ['make', '-C', str(ROOT), 'DESTDIR=' + tmp, 'PREFIX=/opt/dwl']
            subprocess.run(args + ['install'], check=True, capture_output=True)
            prefix = stage / 'opt/dwl'
            files = {'bin/dwl': ROOT / 'dwl',
                     'bin/startdwl': ROOT / 'startdwl',
                     'share/dwl/autostart': ROOT / 'session/bin/dwl-session-start',
                     'share/dwl/wall.png': ROOT / 'session/wall.png',
                     'share/dwl/xdg/foot/foot.ini': ROOT / 'config/foot.ini',
                     'share/fish/vendor_conf.d/dwl-foot.fish': ROOT / 'session/templates/foot-osc133.fish',
                     'share/man/man1/dwl.1': ROOT / 'dwl.1',
                     'share/wayland-sessions/dwl.desktop': ROOT / 'dwl.desktop'}
            for name in ('bemoji', 'dwl-screenshot', 'my-menu-run', 'notesmenu',
                         'otpmenu', 'passmenu', 'powermenu'):
                files['bin/' + name] = ROOT / 'session/bin' / name
            self.assertEqual({str(f.relative_to(prefix)) for f in prefix.rglob('*') if f.is_file()},
                             set(files))
            for name, source in files.items():
                self.assertEqual((prefix / name).read_bytes(), source.read_bytes(), name)
            self.assertEqual(stat.S_IMODE((prefix / 'share/dwl/autostart').stat().st_mode), 0o755)
            self.assertEqual(stat.S_IMODE((prefix / 'share/dwl/wall.png').stat().st_mode), 0o644)
            self.assertIn('Exec=startdwl\n', (prefix / 'share/wayland-sessions/dwl.desktop').read_text())
            subprocess.run(args + ['uninstall'], check=True, capture_output=True)
            for name in files:
                self.assertFalse((prefix / name).exists(), name)

    def test_installed_wallpaper_fallback_outside_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            subprocess.run(['make', '-C', str(ROOT), 'DESTDIR=' + tmp, 'PREFIX=/usr', 'install'], check=True, capture_output=True)
            tools = base / 'tools'
            tools.mkdir()
            swaybg = tools / 'swaybg'
            swaybg.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$LOG"\n')
            swaybg.chmod(0o755)
            log = base / 'log'
            # A running startdwl session exports its own DWL_DEFAULT_WALLPAPER.
            # Exercise the staged fallback without contacting live session services.
            for name in ('dbus-update-activation-environment', 'gpg-connect-agent'):
                stub = tools / name
                stub.write_text('#!/bin/sh\nexit 0\n')
                stub.chmod(0o755)
            env = dict(HOME=tmp, XDG_CONFIG_HOME=str(base / 'config'),
                       PATH=str(tools) + ':/usr/bin:/bin', LOG=str(log))
            subprocess.run([str(base / 'usr/share/dwl/autostart')], cwd=base, env=env, check=True, capture_output=True)
            self.assertEqual(log.read_text().splitlines(), ['-i', str(base / 'usr/share/dwl/wall.png'), '-m', 'fill'])
            copied = base / 'config/dwl/autostart'
            copied.parent.mkdir(parents=True)
            copied.write_bytes((base / 'usr/share/dwl/autostart').read_bytes())
            copied.chmod(0o755)
            env['DWL_DEFAULT_WALLPAPER'] = str(base / 'usr/share/dwl/wall.png')
            log.unlink()
            subprocess.run([str(copied)], cwd=base, env=env, check=True, capture_output=True)
            self.assertEqual(log.read_text().splitlines(), ['-i', str(base / 'usr/share/dwl/wall.png'), '-m', 'fill'])
            override = base / 'config/wallpapers/wall'
            override.parent.mkdir(parents=True)
            override.write_bytes(b'override')
            subprocess.run([str(base / 'usr/share/dwl/autostart')], cwd=base, env=env, check=True, capture_output=True)
            self.assertEqual(log.read_text().splitlines(), ['-i', str(override), '-m', 'fill'])
