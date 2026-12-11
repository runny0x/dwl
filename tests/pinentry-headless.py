#!/usr/bin/env python3
"""Run the installed GTK pinentry as a terminal child on isolated outputs."""
import os
import pathlib
import re
import signal
import subprocess
import tempfile
import time

root = pathlib.Path(__file__).resolve().parent.parent
for backend in os.environ.get('DWL_PINENTRY_BACKENDS', 'wayland,x11').split(','):
    old_sockets = set(pathlib.Path('/tmp/.X11-unix').glob('X[0-9]*'))
    with tempfile.TemporaryDirectory(prefix='dwl-pinentry-', dir=os.environ.get('TMPDIR')) as runtime:
        os.chmod(runtime, 0o700)
        env = dict(os.environ, XDG_RUNTIME_DIR=runtime, WLR_BACKENDS='headless',
                   WLR_RENDERER='pixman', WLR_LIBINPUT_NO_DEVICES='1', GDK_BACKEND=backend)
        with open(pathlib.Path(runtime) / 'log', 'w+') as log:
            compositor = subprocess.Popen([str(root / 'tests/pinentry-instrument')], env=env,
                                          stdout=log, stderr=log)
            terminal = None
            decoy = None
            try:
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    sockets = list(pathlib.Path(runtime).glob('wayland-[0-9]'))
                    xsockets = set(pathlib.Path('/tmp/.X11-unix').glob('X[0-9]*')) - old_sockets
                    if sockets and (backend != 'x11' or xsockets):
                        break
                    if compositor.poll() is not None:
                        raise RuntimeError('compositor exited')
                    time.sleep(.05)
                else:
                    raise RuntimeError('no display socket')
                env['WAYLAND_DISPLAY'] = sockets[0].name
                if backend == 'x11':
                    env['DISPLAY'] = ':' + sorted(xsockets)[0].name[1:]
                command = "printf 'SETTITLE Event Tester\\nGETPIN\\n' | pinentry-gtk; sleep 2"
                terminal = subprocess.Popen(['foot', '-a', 'foot', '-T', 'PinentryParent', 'sh', '-c', command], env=env,
                                            stdout=log, stderr=log, start_new_session=True)
                deadline = time.monotonic() + 10
                text = ''
                while time.monotonic() < deadline:
                    log.flush()
                    text = pathlib.Path(runtime, 'log').read_text(errors='replace')
                    if 'title=[Event Tester]' in text:
                        break
                    if terminal.poll() is not None:
                        break
                    time.sleep(.05)
                # Allow post-map GTK/Xwayland configure and redraw events to settle.
                time.sleep(.5)
                log.flush()
                text = pathlib.Path(runtime, 'log').read_text(errors='replace')
                rows = re.findall(r'CLIENT id=\[([^]]*)\] title=\[Event Tester\] floating=(\d+) noswallow=(\d+) swallowing=(\d+) swallowed=(\d+) geom=(-?\d+),(-?\d+),(\d+),(\d+) area=(-?\d+),(-?\d+),(\d+),(\d+)', text)
                assert rows, text
                row = rows[-1]
                print(backend, row, flush=True)
                appid, *values = row
                floating, noswallow, swallowing, swallowed, x, y, w, h, ax, ay, aw, ah = map(int, values)
                assert appid == ('pinentry-gtk' if backend == 'wayland' else 'Pinentry-gtk'), row
                assert floating == 1 and noswallow == 1 and swallowing == 0 and swallowed == 0, row
                assert abs(2*(x-ax)+w-aw) <= 1 and abs(2*(y-ay)+h-ah) <= 1, row
                parents = re.findall(r'CLIENT id=\[foot\] title=\[PinentryParent\] floating=(\d+) noswallow=(\d+) swallowing=(\d+) swallowed=(\d+)', text)
                assert parents and parents[-1][3] == '0', text
                decoy = subprocess.Popen(['foot', '-a', 'ordinary-client', '-T', 'pinentry-gtk', 'sleep', '3'],
                                         env=env, stdout=log, stderr=log)
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    log.flush()
                    text = pathlib.Path(runtime, 'log').read_text(errors='replace')
                    matches = re.findall(r'CLIENT id=\[ordinary-client\] title=\[pinentry-gtk\] floating=(\d+) noswallow=(\d+)', text)
                    if matches:
                        break
                    time.sleep(.05)
                assert matches and matches[-1] == ('0', '0'), text
            finally:
                if decoy and decoy.poll() is None:
                    decoy.terminate()
                    decoy.wait(timeout=5)
                if terminal and terminal.poll() is None:
                    os.killpg(terminal.pid, signal.SIGTERM)
                    terminal.wait(timeout=5)
                if compositor.poll() is None:
                    compositor.send_signal(signal.SIGTERM)
                    compositor.wait(timeout=5)
