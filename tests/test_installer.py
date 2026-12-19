import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = pathlib.Path(tmp.name)
        self.src = self.base / 'source tree'
        self.src.mkdir()
        shutil.copy2(ROOT / 'install.sh', self.src)
        shutil.copytree(ROOT / 'config', self.src / 'config')
        # Compile a tiny probe against the real profiles. No seat or root access.
        (self.src / 'Makefile').write_text(
            'check-deps:\n\t@true\n'
            'dwl: dwl.c .dwl-profile.h\n\tcc dwl.c -o dwl\n'
            'install: dwl\n\tcp dwl ../installed\n')
        (self.src / 'dwl.c').write_text(
            '#include <stdio.h>\n#include "config/machine.h"\n'
            '#define STR(...) #__VA_ARGS__\n#define EXPAND(x) STR(x)\n'
            'int main(void) { puts(EXPAND(MACHINE_BRIGHTNESS_KEYS)); }\n')
        for tool, body in [('id', 'echo 1000'), ('sudo', 'exec "$@"')]:
            path = self.base / tool
            path.write_text('#!/bin/sh\n' + body + '\n')
            path.chmod(0o755)
        self.env = dict(os.environ, PATH=str(self.base) + ':/usr/bin:/bin')
        for key in ('MAKEFLAGS', 'MAKELEVEL', 'MFLAGS', 'MAKEOVERRIDES'):
            self.env.pop(key, None)

    def invoke(self, *args, answer='', check=True):
        return subprocess.run([self.src / 'install.sh', *args], cwd=self.base,
                              input=answer, env=self.env, text=True,
                              capture_output=True, check=check)

    def test_select_and_switch(self):
        for answer, command in [('x\n2\n', 'brightnessctl'), ('1\n', 'bright up')]:
            self.invoke(answer=answer)
            output = subprocess.check_output([self.base / 'installed'], text=True)
            self.assertIn(command, output)

    def test_build_only(self):
        self.invoke('--build-only', 'laptop')
        self.assertIn('brightnessctl', subprocess.check_output([self.src / 'dwl'], text=True))
        self.assertFalse((self.base / 'installed').exists())

    def test_quit_eof_and_invalid_argument(self):
        self.invoke(answer='q\n')
        self.assertNotEqual(self.invoke(check=False).returncode, 0)
        self.assertNotEqual(self.invoke('unknown', check=False).returncode, 0)
        self.assertFalse((self.src / '.dwl-profile.h').exists())

    def test_failed_build_never_installs_old_binary(self):
        self.invoke('--build-only', 'desktop')
        (self.src / 'dwl.c').write_text('#error build failed\n')
        self.assertNotEqual(self.invoke('laptop', check=False).returncode, 0)
        self.assertFalse((self.base / 'installed').exists())
