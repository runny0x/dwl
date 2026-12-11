import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class StartDwlTests(unittest.TestCase):
    def test_installed_prefix_fallback_without_user_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            prefix = base / 'prefix'
            result = subprocess.run(['make', '-o', 'dwl', 'install', 'PREFIX=' + str(prefix)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            tools = base / 'tools'
            tools.mkdir()
            dwl = prefix / 'bin/dwl'
            dwl.write_text('#!/bin/sh\nexport WAYLAND_DISPLAY=wayland-test\nexec /bin/sh -c "$2"\n')
            dwl.chmod(0o755)
            shadow = tools / 'dwl'
            shadow.write_text('#!/bin/sh\necho shadowed >&2; exit 42\n')
            shadow.chmod(0o755)
            helper = prefix / 'bin/dmenu-term'
            helper.write_text('#!/bin/sh\nprintf helper >> "$LOG"\n')
            helper.chmod(0o755)
            shadow_helper = tools / 'dmenu-term'
            shadow_helper.write_text('#!/bin/sh\nprintf shadow >> "$LOG"\n')
            shadow_helper.chmod(0o755)
            bus = tools / 'dbus-update-activation-environment'
            bus.write_text('#!/bin/sh\nprintf fallback > "$LOG"\nprintf "%s\\n%s\\n" "$XDG_CONFIG_DIRS" "$XDG_DATA_DIRS" > "$LOG.vars"\ndmenu-term\n')
            bus.chmod(0o755)
            env = dict(os.environ, HOME=tmp, PATH=str(tools) + ':' + str(prefix/'bin') + ':/usr/bin:/bin', XDG_CONFIG_HOME=str(base/'absent config'), XDG_RUNTIME_DIR=tmp, DBUS_SESSION_BUS_ADDRESS='fake', LOG=str(base/'log'))
            for k in ('DISPLAY', 'WAYLAND_DISPLAY', 'WAYLAND_SOCKET'):
                env.pop(k, None)
            p = subprocess.run(['startdwl'], env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual((base/'log').read_text(), 'fallbackhelper')
            configdirs, datadirs = (base/'log.vars').read_text().splitlines()
            self.assertEqual(configdirs.split(':')[0], str(prefix/'share/dwl/xdg'))
            self.assertEqual(datadirs.split(':')[0], str(prefix/'share'))
            self.assertFalse((base/'absent config').exists())

    def test_refuses_nested_display_and_missing_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, HOME=tmp, XDG_RUNTIME_DIR=tmp, DISPLAY=':0')
            env.pop('WAYLAND_DISPLAY', None)
            env.pop('WAYLAND_SOCKET', None)
            p = subprocess.run([str(ROOT/'startdwl')], env=env, capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(b'nested', p.stderr)
            env.pop('DISPLAY')
            env.pop('XDG_RUNTIME_DIR')
            p = subprocess.run([str(ROOT/'startdwl')], env=env, capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(b'XDG_RUNTIME_DIR', p.stderr)

    def test_startup_path_executes_with_spaces_and_private_bus(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            xdg = base / 'config with spaces'
            hook = xdg / 'dwl/autostart'
            hook.parent.mkdir(parents=True)
            hook.write_text('#!/bin/sh\nprintf "hook:%s\\n" "$WAYLAND_DISPLAY" > "$LOG"\n')
            hook.chmod(0o755)
            bus = base / 'dbus-run-session'
            bus.write_text('#!/bin/sh\n[ "$1" = -- ] || exit 9\nshift\nexec "$@"\n')
            bus.chmod(0o755)
            dwl = base / 'dwl'
            dwl.write_text('#!/bin/sh\n[ "$1" = -s ] || exit 8\nexport WAYLAND_DISPLAY=wayland-test\nexec /bin/sh -c "$2"\n')
            dwl.chmod(0o755)
            env = dict(os.environ, HOME=tmp, PATH=tmp + ':/usr/bin:/bin', XDG_CONFIG_HOME=str(xdg), XDG_RUNTIME_DIR=tmp, LOG=str(base/'log'))
            for k in ('DISPLAY', 'WAYLAND_DISPLAY', 'WAYLAND_SOCKET', 'DBUS_SESSION_BUS_ADDRESS'):
                env.pop(k, None)
            p = subprocess.run([str(ROOT/'startdwl')], env=env, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual((base/'log').read_text(), 'hook:wayland-test\n')

    def test_terminal_helpers_use_direct_foot_in_selected_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            selected = base / 'selected directory'
            selected.mkdir()
            picker = base / 'dmenu-dir'
            picker.write_text('#!/bin/sh\nprintf "%s\\n" "$SELECTED"\n')
            picker.chmod(0o755)
            foot = base / 'foot'
            foot.write_text('#!/bin/sh\npwd\nfor arg do printf "%s\\n" "$arg"; done\n')
            foot.chmod(0o755)
            env = dict(os.environ, HOME=tmp, SELECTED=str(selected), PATH=tmp + ':/usr/bin:/bin')
            env.pop('TERMINAL', None)
            for name, args in [('dmenu-term', []), ('dmenu-yazi', ['-e', 'yazi'])]:
                p = subprocess.run([str(ROOT/'session/bin'/name)], env=env, capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(p.stdout.splitlines(), [str(selected), *args])

    def test_foot_config_uses_direct_fish(self):
        config = (ROOT / 'config/foot.ini').read_text()
        self.assertIn('shell=fish\n', config)
        self.assertNotIn('dwl-foot-fish', config)

    def test_autostart_uses_xdg_wall_and_reports_swaybg_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            wall = base / 'config with spaces/wallpapers/wall'
            wall.parent.mkdir(parents=True)
            wall.touch()
            swaybg = base / 'swaybg'
            swaybg.write_text('#!/bin/sh\nprintf "wall:%s\\n" "$*" >&2\n')
            swaybg.chmod(0o755)
            env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(wall.parent.parent), PATH=tmp + ':/usr/bin:/bin')
            p = subprocess.run([str(ROOT/'session/bin/dwl-session-start')], env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn('wall:-i ' + str(wall) + ' -m fill', p.stderr)

    def test_launches_dwl_with_startup_and_discards_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            log = base / 'log'
            dwl = base / 'dwl'
            dwl.write_text('#!/bin/sh\nprintf "%s\\n" "$@" "$XDG_SESSION_TYPE" "$XDG_CURRENT_DESKTOP" > "$LOG"\nprintf status\n')
            dwl.chmod(0o755)
            env = dict(os.environ, HOME=tmp, PATH=tmp + ':/usr/bin:/bin', XDG_RUNTIME_DIR=tmp, DBUS_SESSION_BUS_ADDRESS='fake', LOG=str(log))
            for k in ('DISPLAY', 'WAYLAND_DISPLAY', 'WAYLAND_SOCKET'):
                env.pop(k, None)
            p = subprocess.run([str(ROOT/'startdwl')], env=env, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stdout, b'')
            lines = log.read_text().splitlines()
            self.assertEqual(lines[0], '-s')
            self.assertIn('DWL_DEFAULT_AUTOSTART', lines[1])
            self.assertEqual(lines[2:], ['wayland', 'dwl'])
