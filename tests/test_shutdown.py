"""Headless regression: optional XWayland must not break session shutdown."""
import os
import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ShutdownTest(unittest.TestCase):
    @unittest.skipIf(shutil.which('Xwayland'), 'requires an absent XWayland executable')
    def test_shutdown_without_xwayland(self):
        if not (ROOT / 'dwl').exists():
            self.skipTest('build dwl first')
        env = os.environ.copy()
        env.update(WLR_BACKENDS='headless', WLR_RENDERER='pixman')
        result = subprocess.run(
            [str(ROOT / 'dwl'), '-s', 'sleep 1; kill -TERM $PPID'],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            timeout=10, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
