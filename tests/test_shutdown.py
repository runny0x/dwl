"""Headless regression: optional XWayland must not break session shutdown."""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ShutdownTest(unittest.TestCase):
    @unittest.skipIf(shutil.which('Xwayland'), 'requires an absent XWayland executable')
    def test_shutdown_without_xwayland(self):
        if not (ROOT / 'dwl').exists():
            self.skipTest('build dwl first')
        env = os.environ.copy()
        env.pop('WLR_XWAYLAND', None)
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as runtime:
            env.update(WLR_BACKENDS='headless', WLR_RENDERER='pixman', XDG_RUNTIME_DIR=runtime)
            result = subprocess.run(
                [str(ROOT / 'dwl'), '-s', 'sleep 1; kill -TERM $PPID'],
                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                timeout=10, text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        if 'Cannot find Xwayland binary' not in result.stderr:
            self.skipTest('build does not attempt XWayland startup')


if __name__ == '__main__':
    unittest.main()
