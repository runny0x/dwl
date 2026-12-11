#!/usr/bin/env python3
"""Exercise real client map/unmap on a private headless compositor."""
import os
import pathlib
import signal
import subprocess
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
COUNT = int(os.environ.get("DWL_STRESS_COUNT", "100"))
if COUNT < 1:
    raise SystemExit("DWL_STRESS_COUNT must be positive")

with tempfile.TemporaryDirectory(prefix="dwl-stress-", dir=os.environ.get("TMPDIR")) as runtime:
    os.chmod(runtime, 0o700)
    env = os.environ.copy()
    env.update(XDG_RUNTIME_DIR=runtime, WLR_BACKENDS="headless", WLR_RENDERER="pixman",
               WLR_LIBINPUT_NO_DEVICES="1")
    # Sanitizer options belong only to the compositor, not Python or clients.
    compositor_env = env.copy()
    compositor_env.setdefault("ASAN_OPTIONS", "detect_leaks=1:halt_on_error=1")
    compositor_env.setdefault("UBSAN_OPTIONS", "print_stacktrace=1:halt_on_error=1")
    for key in ("ASAN_OPTIONS", "UBSAN_OPTIONS", "LSAN_OPTIONS", "LD_PRELOAD"):
        env.pop(key, None)
    with open(pathlib.Path(runtime, "out"), "w+") as out, open(pathlib.Path(runtime, "err"), "w+") as err:
        compositor = subprocess.Popen([str(ROOT / "tests/dwl-sanitizer")], env=compositor_env, stdout=out, stderr=err)
        client = None
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                sockets = [p for p in pathlib.Path(runtime).glob("wayland-[0-9]*") if not p.name.endswith(".lock")]
                if sockets:
                    break
                if compositor.poll() is not None:
                    raise RuntimeError("compositor exited before creating a socket")
                time.sleep(.02)
            else:
                raise RuntimeError("no Wayland socket")
            env["WAYLAND_DISPLAY"] = sockets[0].name
            for i in range(COUNT):
                title = "DwlStress%06d" % i
                client = subprocess.Popen(["foot", "-a", "dwl-stress", "-T", title, "sh", "-c", "sleep 0.15"],
                                          env=env, stdout=err, stderr=err)
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    out.flush()
                    if "title " + title in pathlib.Path(runtime, "out").read_text():
                        break
                    if client.poll() is not None or compositor.poll() is not None:
                        raise RuntimeError("client or compositor exited before mapping " + title)
                    time.sleep(.01)
                else:
                    raise RuntimeError("timed out waiting for " + title)
                if client.wait(timeout=10) != 0:
                    raise RuntimeError("client failed: " + title)
                client = None
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    out.flush()
                    text = pathlib.Path(runtime, "out").read_text()
                    titles = [line for line in text.splitlines() if " title " in line]
                    if titles and titles[-1].endswith(" title "):
                        break
                    if compositor.poll() is not None:
                        raise RuntimeError("compositor exited before unmapping " + title)
                    time.sleep(.01)
                else:
                    raise RuntimeError("timed out waiting for unmap of " + title)
            print("stress: %d real Wayland clients mapped and unmapped" % COUNT, flush=True)
        finally:
            if client and client.poll() is None:
                client.terminate()
                client.wait(timeout=5)
            if compositor.poll() is None:
                compositor.send_signal(signal.SIGTERM)
                try:
                    compositor.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    compositor.kill()
                    compositor.wait()
                    raise RuntimeError("compositor did not shut down")
            err.flush()
            diagnostics = pathlib.Path(runtime, "err").read_text(errors="replace")
            if diagnostics:
                print("compositor/client diagnostics:\n" + diagnostics, flush=True)
            print("compositor shutdown status:", compositor.returncode, flush=True)
            if compositor.returncode != 0:
                raise RuntimeError("compositor did not shut down cleanly")
