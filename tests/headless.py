#!/usr/bin/env python3
"""Isolated native-Wayland smoke test; requires foot and the headless backend."""
import os
import pathlib
import re
import signal
import subprocess
import tempfile
import time

root = pathlib.Path(__file__).resolve().parent.parent
xwayland = bool(os.environ.get("DWL_TEST_XWAYLAND"))
xterm_parent = bool(os.environ.get("DWL_TEST_XTERM_PARENT"))
close_parent = bool(os.environ.get("DWL_TEST_CLOSE_PARENT"))
scratch = bool(os.environ.get("DWL_TEST_SCRATCH"))
scratch_toggle = bool(os.environ.get("DWL_TEST_SCRATCH_TOGGLE"))
existing_x_sockets = set(pathlib.Path("/tmp/.X11-unix").glob("X[0-9]*"))
with tempfile.TemporaryDirectory(prefix="dwl-swallow-", dir=os.environ.get("TMPDIR")) as runtime:
    os.chmod(runtime, 0o700)
    env = os.environ.copy()
    env.update(XDG_RUNTIME_DIR=runtime, WLR_BACKENDS="headless", WLR_RENDERER="pixman",
               WLR_LIBINPUT_NO_DEVICES="1")
    with open(pathlib.Path(runtime) / "out", "w+") as out, open(pathlib.Path(runtime) / "err", "w+") as err:
        command = [str(root / "tests/dwl-headless")]
        if os.environ.get("DWL_TEST_GDB"):
            command = ["gdb", "-batch", "-ex", "run", "-ex", "bt", "--args"] + command
        compositor = subprocess.Popen(command, env=env, stdout=out, stderr=err)
        client = None
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                sockets = list(pathlib.Path(runtime).glob("wayland-[0-9]*"))
                sockets = [p for p in sockets if not p.name.endswith(".lock")]
                if sockets:
                    break
                if compositor.poll() is not None:
                    raise RuntimeError("compositor exited before creating a socket")
                time.sleep(.05)
            else:
                raise RuntimeError("no Wayland socket")
            env["WAYLAND_DISPLAY"] = sockets[0].name
            if xwayland or xterm_parent:
                while time.monotonic() < deadline:
                    new_sockets = set(pathlib.Path("/tmp/.X11-unix").glob("X[0-9]*")) - existing_x_sockets
                    if new_sockets:
                        env["DISPLAY"] = ":" + sorted(new_sockets)[0].name[1:]
                        break
                    time.sleep(.05)
                else:
                    raise RuntimeError("no Xwayland socket")
            if os.environ.get("DWL_TEST_WAYLAND_DEBUG"):
                env["WAYLAND_DEBUG"] = "client"
            child_command = ('xterm -title SwallowChild -e sleep 2' if xwayland else
                'env WAYLAND_DEBUG=client foot -a swallow-child -T SwallowChild sh -c "sleep 2" 2> "$XDG_RUNTIME_DIR/child.log"')
            if close_parent:
                child_command = 'nohup ' + child_command + ' >/dev/null'
            parent_id = "spterm" if scratch else "foot"
            parent_command = (["xterm", "-class", parent_id, "-title", "SwallowTerminal", "-e"] if xterm_parent else
                              ["foot", "--config", str(root / "config/foot.ini")] +
                              (["--app-id=spterm"] if scratch else []) + ["-T", "SwallowTerminal"])
            client = subprocess.Popen(parent_command + ["sh", "-c", 'sleep 1; ' + child_command + '; sleep 3'],
                env=env, stdout=err, stderr=err)
            deadline = time.monotonic() + 10
            x_geometry_ok = False
            killed_at = None
            toggle_stage = 0
            toggle_offset = 0
            while time.monotonic() < deadline:
                out.flush()
                text = pathlib.Path(runtime, "out").read_text()
                first = text.find("title SwallowTerminal")
                middle = text.find("title SwallowChild", first + 1)
                last = text.find("title SwallowTerminal", middle + 1) if middle >= 0 else -1
                sizes = re.findall(r"swallow state 1 1 (\d+) (\d+)", text)
                if scratch_toggle and middle >= 0 and toggle_stage == 0:
                    subprocess.run([os.environ["WTYPE"], "-M", "logo", "-k", "grave", "-m", "logo"], env=env, check=True)
                    toggle_offset = len(text)
                    toggle_stage = 1
                elif scratch_toggle and toggle_stage == 1 and "title \n" in text[toggle_offset:]:
                    subprocess.run([os.environ["WTYPE"], "-M", "logo", "-k", "grave", "-m", "logo"], env=env, check=True)
                    toggle_offset = len(text)
                    toggle_stage = 2
                elif scratch_toggle and toggle_stage == 2 and "title SwallowChild" in text[toggle_offset:]:
                    toggle_stage = 3
                if xwayland and middle >= 0 and last < 0:
                    geometry = subprocess.run(["xdotool", "search", "--name", "^SwallowChild$", "getwindowgeometry", "--shell"],
                                              env=env, capture_output=True, text=True)
                    x_geometry_ok |= any("WIDTH=" + w + "\n" in geometry.stdout and
                                         "HEIGHT=" + h + "\n" in geometry.stdout for w, h in sizes)
                if close_parent and middle >= 0 and killed_at is None:
                    client.kill()
                    client.wait(timeout=5)
                    killed_at = time.monotonic()
                if killed_at is not None and time.monotonic() - killed_at > .8:
                    titles = [line for line in text.splitlines() if " title " in line]
                    if not titles or not titles[-1].endswith("SwallowChild"):
                        raise RuntimeError("child did not remain focused after terminal exit")
                    print("headless: child survives terminal exit")
                    break
                if not close_parent and first >= 0 and middle > first and last > middle:
                    if scratch_toggle and toggle_stage != 3:
                        raise RuntimeError("scratch child did not hide and show again")
                    if not sizes:
                        raise RuntimeError("no visible swallowed child with hidden terminal")
                    if xwayland and not x_geometry_ok:
                        raise RuntimeError("Xwayland child geometry did not match compositor")
                    if not xwayland:
                        trace = pathlib.Path(runtime, "child.log").read_text()
                        if not any(".configure(" + w + ", " + h + "," in trace for w, h in sizes):
                            raise RuntimeError("Wayland child geometry did not match compositor")
                    print("headless %s terminal / %s child: swallow and restore passed" %
                          ("Xwayland" if xterm_parent else "Wayland", "Xwayland" if xwayland else "Wayland"))
                    break
                if compositor.poll() is not None:
                    raise RuntimeError("compositor exited during test")
                time.sleep(.05)
            else:
                raise RuntimeError("expected focus sequence not observed")
        except Exception:
            err.flush()
            out.flush()
            print("compositor output:\n", pathlib.Path(runtime, "out").read_text())
            print("diagnostics:\n", pathlib.Path(runtime, "err").read_text())
            raise
        finally:
            if os.environ.get("DWL_TEST_WAYLAND_DEBUG"):
                err.flush()
                print(pathlib.Path(runtime, "err").read_text())
            if client and client.poll() is None:
                client.terminate()
                client.wait(timeout=5)
            if compositor.poll() is None:
                compositor.send_signal(signal.SIGTERM)
                compositor.wait(timeout=5)
            print("compositor shutdown status:", compositor.returncode)
            if compositor.returncode != 0:
                raise RuntimeError("compositor did not shut down cleanly")
