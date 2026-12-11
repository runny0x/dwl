import os
import pathlib
import pty
import select
import subprocess
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
WRAPPER = ROOT / 'session/bin/dwl-foot-fish'
C = b'\x1b]133;C\x1b\\'
D = b'\x1b]133;D\x1b\\'

class FishHook(unittest.TestCase):
    def test_interactive_markers_and_status(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            home = pathlib.Path(tmp)
            config = home / '.config/fish'
            config.mkdir(parents=True)
            (config / 'config.fish').write_text('function fish_prompt; printf "PROMPT:%s> " $status; end\nset -g fish_greeting\nprintf "STARTUP-OK\\n"\n')
            env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(home / '.config'), XDG_DATA_HOME=str(home / '.local/share'), XDG_STATE_HOME=str(home / '.local/state'), TERM='dumb')
            master, slave = pty.openpty()
            proc = subprocess.Popen([str(WRAPPER)], stdin=slave, stdout=slave, stderr=slave, env=env, start_new_session=True)
            os.close(slave)
            def read_until(token):
                result = b''
                deadline = time.monotonic() + 8
                while token not in result and time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        result += os.read(master, 65536)
                self.assertIn(token, result, repr(result))
                return result
            try:
                startup = read_until(b'PROMPT:0> ')
                self.assertIn(b'STARTUP-OK', startup)
                os.write(master, b'printf "OUTPUT-OK\\n"; false\n')
                output = read_until(b'PROMPT:1> ')
                self.assertLess(output.index(C), output.index(b'OUTPUT-OK\r\n', output.index(C)))
                self.assertLess(output.index(b'OUTPUT-OK\r\n', output.index(C)), output.index(D))
            finally:
                proc.terminate()
                proc.wait(timeout=5)
                os.close(master)

    def test_noninteractive_has_no_markers(self):
        p = subprocess.run([str(WRAPPER), '-c', 'printf plain'], capture_output=True, check=True)
        self.assertEqual(p.stdout, b'plain')

if __name__ == '__main__':
    unittest.main()
