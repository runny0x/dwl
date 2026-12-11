#!/usr/bin/env python3
"""Exercise real foot mapping and later commits on an isolated headless output."""
import os
import pathlib
import re
import signal
import subprocess
import tempfile
import time

root = pathlib.Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix='dwl-geometry-', dir=os.environ.get('TMPDIR')) as runtime:
    os.chmod(runtime, 0o700)
    env = dict(os.environ, XDG_RUNTIME_DIR=runtime, WLR_BACKENDS='headless',
               WLR_RENDERER='pixman', WLR_LIBINPUT_NO_DEVICES='1')
    with open(pathlib.Path(runtime) / 'log', 'w+') as log:
        compositor = subprocess.Popen([str(root / 'tests/scratch-instrument')], env=env,
                                      stdout=subprocess.DEVNULL, stderr=log)
        client = None
        try:
            for _ in range(200):
                sockets = list(pathlib.Path(runtime).glob('wayland-[0-9]'))
                if sockets:
                    break
                if compositor.poll() is not None:
                    raise RuntimeError('compositor exited')
                time.sleep(.05)
            else:
                raise RuntimeError('no Wayland socket')
            env['WAYLAND_DISPLAY'] = sockets[0].name
            command = ['foot', '-a', 'spterm']
            if os.environ.get('DWL_TEST_SIZE'):
                command += ['-w', os.environ['DWL_TEST_SIZE']]
            client = subprocess.Popen(command + ['sh', '-c', 'printf initial; sleep 0.5; printf later; sleep 5'],
                                      env=env, stdout=log, stderr=log)
            time.sleep(2)
            log.flush()
            text = pathlib.Path(runtime, 'log').read_text()
            rows = re.findall(r'SCRATCH (-?\d+) (-?\d+) (\d+) (\d+) AREA (-?\d+) (-?\d+) (\d+) (\d+)', text)
            assert rows, text
            commits = re.findall(r'^COMMIT ', text, re.MULTILINE)
            assert 2 <= len(commits) < 30, (len(commits), text)
            assert 'HIDDEN 1' in text and 'SHOWN 1 ' in text, text
            x, y, w, h, ax, ay, aw, ah = map(int, rows[-1])
            shown = re.findall(r'SHOWN 1 (-?\d+) (-?\d+) (\d+) (\d+)', text)
            assert tuple(map(int, shown[-1])) == (x, y, w, h), (shown, rows[-1])
            surfaces = re.findall(r'SURFACE (\d+) (\d+)', text)
            sw, sh = map(int, surfaces[-1])
            borders = re.findall(r'^SCRATCH .* BORDER (\d+)$', text, re.MULTILINE)
            bw = int(borders[-1])
            assert 0 < sw <= w - 2 * bw and 0 < sh <= h - 2 * bw, (surfaces[-1], rows[-1], bw)
            if os.environ.get('DWL_TEST_SCALE'):
                assert aw == 640, (aw, text)
            assert ax <= x and x + w <= ax + aw, (x, y, w, h, ax, ay, aw, ah)
            assert ay <= y and y + h <= ay + ah, (x, y, w, h, ax, ay, aw, ah)
            assert abs(2 * (x - ax) + w - aw) <= 1, (x, y, w, h, ax, ay, aw, ah)
            assert abs(2 * (y - ay) + h - ah) <= 1, (x, y, w, h, ax, ay, aw, ah)
            initial = tuple(map(int, rows[0]))
            if initial[2] <= aw and initial[3] <= ah:
                assert (w, h) == initial[2:4], (initial, rows[-1])
            print('scratch geometry after map and later commit:', rows[-1])
        finally:
            if client and client.poll() is None:
                client.terminate()
                client.wait(timeout=5)
            if compositor.poll() is None:
                compositor.send_signal(signal.SIGTERM)
                compositor.wait(timeout=5)
