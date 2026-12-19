import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = (ROOT / 'config.h').read_text()

class BindingsTest(unittest.TestCase):
    def test_media_keys_do_not_focus_monitors(self):
        for key, command in [('slash', 'mpc toggle'), ('comma', 'mpc prev'), ('period', 'mpc next')]:
            self.assertRegex(CONFIG, r'XKB_KEY_' + key + r'\s*,\s*spawn\s*,\s*SHCMD\("' + command + r'"\)')

    def test_keyboard_and_profiles(self):
        self.assertIn('.layout = "us"', CONFIG)
        self.assertIn('.variant = "altgr-intl"', CONFIG)
        self.assertIn('#include "config/machine.h"', CONFIG)
        for name in ('desktop', 'laptop'):
            self.assertTrue((ROOT / 'config' / ('machine-' + name + '.h')).is_file())

    def test_bar_keyboard_toggle(self):
        self.assertRegex(CONFIG, r'MODKEY\|WLR_MODIFIER_SHIFT\s*,\s*XKB_KEY_backslash\s*,\s*togglebar')

    def test_run_launcher_uses_configurable_picker_wrapper(self):
        self.assertIn('"my-menu-run"', CONFIG)

    def test_screenshots(self):
        for mode in ('full', 'area', 'save'):
            self.assertIn('dwl-screenshot ' + mode, CONFIG)

if __name__ == '__main__':
    unittest.main()
