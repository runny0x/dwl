import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class FootPort(unittest.TestCase):
    def test_config_accepted_by_foot(self):
        result = subprocess.run(['foot', '--check-config', '--config', str(ROOT / 'config/foot.ini')], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_install_supplies_xdg_configuration_examples(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            prefix = pathlib.Path(tmp) / 'prefix with spaces'
            args = ['make', '-C', str(ROOT), 'PREFIX=' + str(prefix)]
            subprocess.run(args + ['install'], check=True, capture_output=True)
            self.assertEqual((prefix / 'share/dwl/xdg/foot/foot.ini').read_bytes(), (ROOT / 'config/foot.ini').read_bytes())
            self.assertEqual((prefix / 'share/fish/vendor_conf.d/dwl-foot.fish').read_bytes(), (ROOT / 'session/templates/foot-osc133.fish').read_bytes())
            self.assertIn('shell=fish', (prefix / 'share/dwl/xdg/foot/foot.ini').read_text())
            env = dict(os.environ, XDG_CONFIG_HOME=str(prefix / 'no-user-config'),
                       XDG_CONFIG_DIRS=str(prefix / 'share/dwl/xdg'))
            self.assertEqual(subprocess.run(['foot', '--check-config'], env=env, capture_output=True).returncode, 0)
            (prefix / 'share/dwl/xdg/foot/foot.ini').write_text('invalid-key=1\n')
            self.assertNotEqual(subprocess.run(['foot', '--check-config'], env=env, capture_output=True).returncode, 0)
            subprocess.run(args + ['uninstall'], check=True, capture_output=True)
            self.assertFalse((prefix / 'share/dwl/xdg/foot/foot.ini').exists())
            self.assertFalse((prefix / 'share/fish/vendor_conf.d/dwl-foot.fish').exists())

    def test_compositor_uses_standalone_terminal_and_rules(self):
        config = (ROOT / 'config.h').read_text()
        self.assertIn('{ "foot",', config)
        self.assertIn('{ "spterm",', config)
        self.assertIn('exec foot -D', config)
        self.assertIn('--app-id=spterm', config)
        self.assertNotIn('dwl-foot', config)
        self.assertNotIn('SHCMD("kitty', config)


if __name__ == '__main__':
    unittest.main()
