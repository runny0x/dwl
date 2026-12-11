import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
INSTALL = ROOT / 'install.py'

class InstallEntryTests(unittest.TestCase):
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
            for _ in range(2):
                result = subprocess.run(cmd + ['uninstall'], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((prefix / 'bin/dwl').exists())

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
