import os
import json
import hashlib
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
INSTALL = ROOT / 'install.py'

class InstallEntryTests(unittest.TestCase):
    def test_installed_wallpaper_fallback_and_safe_uninstall(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_bytes(b'binary')
            prefix = base / 'prefix with spaces'
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix)]
            subprocess.run(cmd + ['install', '--binary', str(binary)], check=True, capture_output=True)
            wall = prefix / 'share/dwl/wall.png'
            self.assertEqual(wall.read_bytes(), (ROOT / 'session/wall.png').read_bytes())
            manifest = json.loads((prefix / '.dwl-install-manifest.json').read_text())
            self.assertEqual(manifest['share/dwl/wall.png']['sha256'], hashlib.sha256(wall.read_bytes()).hexdigest())
            tools = base / 'tools'
            tools.mkdir()
            swaybg = tools / 'swaybg'
            swaybg.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$LOG"\n')
            swaybg.chmod(0o755)
            log = base / 'log'
            env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(base / 'config'), PATH=str(tools) + ':/usr/bin:/bin', LOG=str(log))
            start = prefix / 'bin/dwl-session-start'
            subprocess.run([str(start)], env=env, check=True, capture_output=True)
            self.assertEqual(log.read_text().splitlines(), ['-i', str(wall), '-m', 'fill'])
            override = base / 'config/wallpapers/wall'
            override.parent.mkdir(parents=True)
            override.write_bytes(b'override')
            subprocess.run([str(start)], env=env, check=True, capture_output=True)
            self.assertEqual(log.read_text().splitlines(), ['-i', str(override), '-m', 'fill'])
            wall.write_bytes(b'modified')
            result = subprocess.run(cmd + ['uninstall'], check=True, capture_output=True, text=True)
            self.assertIn('share/dwl/wall.png', result.stdout)
            self.assertEqual(wall.read_bytes(), b'modified')
            self.assertEqual(override.read_bytes(), b'override')

    def test_legacy_manifest_preserves_files_without_known_modes(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_bytes(b'binary')
            prefix = base / 'prefix'
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix)]
            subprocess.run(cmd + ['install', '--binary', str(binary)], check=True, capture_output=True)
            manifest = prefix / '.dwl-install-manifest.json'
            records = json.loads(manifest.read_text())
            manifest.write_text(json.dumps({name: record['sha256'] for name, record in records.items()}))
            result = subprocess.run(cmd + ['uninstall'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('preserved modified files', result.stdout)
            self.assertTrue(all((prefix / name).is_file() for name in records))

    def test_manifest_path_traversal_is_rejected_before_removal(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            prefix = base / 'prefix'
            prefix.mkdir()
            outside = base / 'victim'
            outside.write_bytes(b'victim')
            manifest = prefix / '.dwl-install-manifest.json'
            manifest.write_text(json.dumps({'bin/../../victim': hashlib.sha256(b'victim').hexdigest()}))
            result = subprocess.run(['python3', str(INSTALL), '--prefix', str(prefix), 'uninstall'], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(outside.read_bytes(), b'victim')
            self.assertTrue(manifest.exists())

    def test_refuses_untrusted_writable_ancestor(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            shared = base / 'shared'
            shared.mkdir(mode=0o777)
            shared.chmod(0o777)
            binary = base / 'binary'
            binary.write_bytes(b'binary')
            prefix = shared / 'prefix'
            result = subprocess.run(['python3', str(INSTALL), '--prefix', str(prefix),
                                     'install', '--binary', str(binary)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(prefix.exists())

    def test_uninstall_accepts_recorded_helper_not_in_checkout(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_bytes(b'binary')
            prefix = base / 'prefix'
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix)]
            subprocess.run(cmd + ['install', '--binary', str(binary)], check=True, capture_output=True)
            extra = prefix / 'bin/old-helper'
            extra.write_bytes(b'old helper')
            extra.chmod(0o755)
            manifest = prefix / '.dwl-install-manifest.json'
            data = json.loads(manifest.read_text())
            data['bin/old-helper'] = {'sha256': hashlib.sha256(b'old helper').hexdigest(), 'mode': 0o755}
            manifest.write_text(json.dumps(data))
            result = subprocess.run(cmd + ['uninstall'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(extra.exists())

    def test_isolated_install_repeat_and_uninstall(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            prefix = pathlib.Path(tmp) / 'prefix'
            binary = pathlib.Path(tmp) / 'dwl-built'
            binary.write_bytes(b'#!/bin/sh\nexit 0\n')
            binary.chmod(0o755)
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix)]
            for action in ('install', 'install'):
                result = subprocess.run(cmd + [action, '--binary', str(binary)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((prefix / 'bin/dwl').read_bytes(), binary.read_bytes())
            self.assertTrue((prefix / 'bin/dwl-tty').is_file())
            self.assertTrue((prefix / 'share/dwl/wall.png').is_file())
            for _ in range(2):
                result = subprocess.run(cmd + ['uninstall'], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((prefix / 'bin/dwl').exists())
            self.assertFalse((prefix / 'share/dwl/wall.png').exists())

    def test_launcher_refuses_graphical_session_without_starting(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_text('#!/bin/sh\ntouch "$HOME/started"\n')
            prefix = base / 'prefix'
            subprocess.run(['python3', str(INSTALL), '--prefix', str(prefix), 'install', '--binary', str(binary)], check=True, capture_output=True)
            env = dict(os.environ, HOME=tmp, DISPLAY=':1')
            result = subprocess.run([str(prefix / 'bin/dwl-tty')], env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((base / 'started').exists())

    def test_launcher_logs_session_output_and_exit_status(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_text('#!/bin/sh\necho compositor-output\necho backend=$WLR_BACKENDS\necho compositor-error >&2\nexit 23\n')
            prefix = base / 'prefix'
            subprocess.run(['python3', str(INSTALL), '--prefix', str(prefix), 'install', '--binary', str(binary)], check=True, capture_output=True)
            fakebin = base / 'fakebin'
            fakebin.mkdir()
            tty = fakebin / 'tty'
            tty.write_text('#!/bin/sh\necho /dev/tty9\n')
            tty.chmod(0o755)
            dbus = fakebin / 'dbus-run-session'
            dbus.write_text('#!/bin/sh\necho isolated-bus\nshift\nexec "$@"\n')
            dbus.chmod(0o755)
            env = dict(os.environ, HOME=tmp, PATH=str(fakebin) + ':' + os.environ['PATH'], XDG_RUNTIME_DIR=tmp, DBUS_SESSION_BUS_ADDRESS='test')
            for name in ('DISPLAY', 'WAYLAND_DISPLAY', 'WAYLAND_SOCKET', 'XDG_STATE_HOME'):
                env.pop(name, None)
            result = subprocess.run([str(prefix / 'bin/dwl-tty')], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 23, result.stderr)
            logs = list((base / '.local/state/dwl-test').glob('*.log'))
            self.assertEqual(len(logs), 1)
            self.assertIn('isolated-bus', logs[0].read_text())
            self.assertIn('compositor-output', logs[0].read_text())
            self.assertIn('backend=drm,libinput', logs[0].read_text())
            self.assertIn('compositor-error', logs[0].read_text())

    def test_conflict_and_symlink_are_not_overwritten(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_bytes(b'built binary')
            prefix = base / 'prefix'
            (prefix / 'bin').mkdir(parents=True)
            original = prefix / 'bin/dwl'
            original.write_text('existing')
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix), 'install', '--binary', str(binary)]
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(original.read_text(), 'existing')
            original.unlink()
            outside = base / 'outside'
            outside.mkdir()
            (prefix / 'bin').rmdir()
            (prefix / 'bin').symlink_to(outside, target_is_directory=True)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(list(outside.iterdir()), [])

    def test_permission_change_is_preserved_and_repeat_install_refused(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_bytes(b'binary')
            prefix = base / 'prefix'
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix)]
            subprocess.run(cmd + ['install', '--binary', str(binary)], check=True, capture_output=True)
            target = prefix / 'bin/dwl'
            target.chmod(0o644)
            self.assertNotEqual(subprocess.run(cmd + ['install', '--binary', str(binary)], capture_output=True).returncode, 0)
            subprocess.run(cmd + ['uninstall'], check=True, capture_output=True)
            self.assertTrue(target.exists())
            self.assertEqual(target.stat().st_mode & 0o777, 0o644)

    def test_uninstall_preserves_user_modified_file(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            base = pathlib.Path(tmp)
            binary = base / 'binary'
            binary.write_bytes(b'binary')
            prefix = base / 'prefix'
            cmd = ['python3', str(INSTALL), '--prefix', str(prefix)]
            subprocess.run(cmd + ['install', '--binary', str(binary)], check=True, capture_output=True)
            target = prefix / 'bin/dwl'
            target.write_bytes(b'user modification')
            self.assertNotEqual(subprocess.run(cmd + ['install', '--binary', str(binary)], capture_output=True).returncode, 0)
            subprocess.run(cmd + ['uninstall'], check=True, capture_output=True)
            self.assertEqual(target.read_bytes(), b'user modification')
            self.assertFalse((prefix / 'bin/dwl-tty').exists())

if __name__ == '__main__':
    unittest.main()
