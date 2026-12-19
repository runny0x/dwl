import ast
import os
import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIN = ROOT / 'session/bin'


class TerminalCwdTests(unittest.TestCase):
    def test_compositor_terminal_commands_start_in_home(self):
        config = (ROOT / 'config.h').read_text()
        arrays = {}
        for name in ('termcmd', 'scratchcmd'):
            match = re.search(r'static const char \*' + name + r'\[\] = \{ (.*?) \};', config)
            self.assertIsNotNone(match)
            arrays[name] = [ast.literal_eval(s) for s in re.findall(r'"(?:\\.|[^"\\])*"', match.group(1))]
        commands = dict(arrays)
        for key in ('w', 'r'):
            match = re.search(r'XKB_KEY_' + key + r',\s+spawn,\s+SHCMD\(("(?:\\.|[^"\\])*")\)', config)
            self.assertIsNotNone(match)
            commands[key] = ['/bin/sh', '-c', ast.literal_eval(match.group(1))]
        expected = {'termcmd': [], 'scratchcmd': ['--app-id=spterm', '--window-size-pixels=1600x850'], 'w': ['nmtui'], 'r': ['htop']}
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            home = base / 'home with spaces'
            other = base / 'other'
            tools = base / 'tools'
            for path in (home, other, tools):
                path.mkdir()
            foot = tools / 'foot'
            foot.write_text('#!/bin/sh\n[ "$1" = -D ] || exit 9\ncd "$2" || exit 8\nshift 2\npwd > "$LOG"\nfor arg do printf "%s\\n" "$arg" >> "$LOG"; done\n')
            foot.chmod(0o755)
            log = base / 'log'
            env = dict(os.environ, HOME=str(home), PATH=f'{BIN}:{tools}:/usr/bin:/bin', LOG=str(log))
            for name, command in commands.items():
                with self.subTest(name=name):
                    result = subprocess.run(command, cwd=other, env=env, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(log.read_text().splitlines(), [str(home), *expected[name]])

    def test_direct_foot_preserves_inherited_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            home = base / 'home'
            other = base / 'selected directory'
            tools = base / 'tools'
            for path in (home, other, tools):
                path.mkdir()
            foot = tools / 'foot'
            foot.write_text('#!/bin/sh\npwd\n')
            foot.chmod(0o755)
            env = dict(os.environ, HOME=str(home), PATH=f'{tools}:/usr/bin:/bin')
            result = subprocess.run(['foot'], cwd=other, env=env, capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.strip(), str(other))


if __name__ == '__main__':
    unittest.main()
