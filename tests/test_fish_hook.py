import os
import fcntl
import termios
import pathlib
import pty
import select
import subprocess
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
WRAPPER = 'fish'
HOOK = ROOT / 'session/templates/foot-osc133.fish'
C = b'\x1b]133;C\x1b\\'
D = b'\x1b]133;D\x1b\\'

class FishHook(unittest.TestCase):
    def test_interactive_markers_and_status(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            home = pathlib.Path(tmp)
            config = home / '.config/fish'
            config.mkdir(parents=True)
            (config / 'conf.d').mkdir()
            (config / 'conf.d/foot-osc133.fish').write_text(HOOK.read_text())
            (config / 'config.fish').write_text('function fish_prompt; printf "PROMPT:%s> " $status; end\nset -g fish_greeting\nprintf "STARTUP-OK\\n"\n')
            env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(home / '.config'), XDG_DATA_HOME=str(home / '.local/share'), XDG_STATE_HOME=str(home / '.local/state'), TERM='dumb', DWL_FOOT_OSC133='1')
            env.pop('TERM_PROGRAM', None)
            master, slave = pty.openpty()
            def controlling_tty():
                os.setsid()
                fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
            proc = subprocess.Popen([str(WRAPPER), '-i'], stdin=slave, stdout=slave, stderr=slave, env=env, preexec_fn=controlling_tty)
            os.close(slave)
            def read_until(token):
                result = b''
                deadline = time.monotonic() + 8
                while token not in result and time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        try:
                            result += os.read(master, 65536)
                        except OSError:
                            self.fail(f'fish exited: {result!r}')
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
                proc.kill()
                proc.wait(timeout=5)
                os.close(master)

    def test_noninteractive_has_no_markers(self):
        p = subprocess.run([str(WRAPPER), '-c', 'printf plain'], capture_output=True, check=True)
        self.assertEqual(p.stdout, b'plain')

if __name__ == '__main__':
    unittest.main()
