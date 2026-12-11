import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent

class FootPort(unittest.TestCase):
    def test_config_accepted_by_foot(self):
        result = subprocess.run(['foot', '--check-config', '--config', str(ROOT/'config/foot.ini')], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_installed_launcher_uses_private_config_and_forwards_arguments(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            prefix = pathlib.Path(tmp) / 'prefix with spaces'
            subprocess.run(['python3', str(ROOT/'install.py'), '--prefix', str(prefix), 'install', '--binary', '/bin/true'], check=True, capture_output=True)
            self.assertEqual((prefix/'share/dwl/foot.ini').read_bytes(), (ROOT/'config/foot.ini').read_bytes())
            self.assertIn('shell=dwl-foot-fish', (prefix/'share/dwl/foot.ini').read_text())
            self.assertTrue((prefix/'bin/dwl-foot-fish').is_file())
            fake = pathlib.Path(tmp)/'fake'; fake.mkdir()
            (fake/'foot').write_text('#!/bin/sh\nprintf "%s\\n" "$@"\nprintf "PATH=%s\\n" "$PATH" >&2\n')
            (fake/'foot').chmod(0o755)
            env = dict(os.environ, PATH=str(fake)+':'+os.environ['PATH'])
            result = subprocess.run([str(prefix/'bin/dwl-foot'), '--app-id=spterm', 'fish'], env=env, text=True, capture_output=True, check=True)
            self.assertEqual(result.stdout.splitlines(), ['--config', str(prefix/'share/dwl/foot.ini'), '--app-id=spterm', 'fish'])
            self.assertEqual(result.stderr.strip(), 'PATH=' + str(prefix/'bin') + ':' + env['PATH'])
            subprocess.run(['python3', str(ROOT/'install.py'), '--prefix', str(prefix), 'uninstall'], check=True, capture_output=True)
            self.assertFalse((prefix/'share/dwl/foot.ini').exists())

    def test_fish_launcher_resolves_fish_on_path(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            fake = pathlib.Path(tmp) / 'fish'
            fake.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            fake.chmod(0o755)
            env = dict(os.environ, PATH=tmp + ':' + os.environ['PATH'])
            result = subprocess.run([str(ROOT/'session/bin/dwl-foot-fish'), 'two words'], env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines()[0], '-C')
            self.assertEqual(result.stdout.splitlines()[-1], 'two words')

    def test_launcher_rejects_colon_in_path(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            prefix = pathlib.Path(tmp) / 'prefix:unsafe'
            subprocess.run(['python3', str(ROOT/'install.py'), '--prefix', str(prefix), 'install', '--binary', '/bin/true'], check=True, capture_output=True)
            result = subprocess.run([str(prefix/'bin/dwl-foot')], text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('colon', result.stderr)

    def test_compositor_uses_standalone_launcher_and_terminal_rules(self):
        config = (ROOT/'config.def.h').read_text()
        self.assertIn('{ "foot",', config)
        self.assertIn('{ "spterm",', config)
        self.assertIn('"dwl-foot", "--home", "--app-id=spterm"', config)
        self.assertNotIn('SHCMD("kitty', config)

if __name__ == '__main__': unittest.main()
