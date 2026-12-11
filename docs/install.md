# Build, installation, trial and rollback

These instructions assess integrated source `6678ad9`, upstream base `98bea2c27f99c549023fb394bfd983a439d8ccb9`; recheck for later revisions. They do not alter your running X11 session. Read [session/README.md](../session/README.md) for precise launcher and script semantics and [feature parity](feature-parity.md) before deciding to switch.

## Dependencies

Install compiler and development headers, `make`, `pkg-config`, `wayland-scanner`, `wayland-protocols`, Wayland server, libinput, xkbcommon and wlroots **0.20**, built with the required libinput/backend support. The Makefile asks for `wayland-server xkbcommon libinput pixman-1 fcft` and `wlroots-0.20`; it generates headers from the installed protocol XML and the bundled XML. Local wlroots was 0.20.2; this is an observed version, not a guarantee for other hosts. Protocol XML must include staging ext-image-copy-capture and cursor-shape. Package names vary by distribution. Inspect with:

```sh
pkg-config --modversion wlroots-0.20 wayland-server xkbcommon libinput pixman-1 fcft tllist wayland-protocols
pkg-config --variable=wayland_scanner wayland-scanner
```

This source's `config.mk` **enables XWayland** (`XWAYLAND=-DXWAYLAND`, `XLIBS=xcb xcb-icccm`): install their development packages, a wlroots build with XWayland support and the **Xwayland executable at runtime**. To build without it explicitly override both variables: `make XWAYLAND= XLIBS=`. A disabled or missing Xwayland prevents X11-only clients; compiling support alone does not establish that it starts or that clipboard bridging works.

The integrated bar requires **fcft** and **pixman-1** through pkg-config. On this host fcft 3.3.3 declares **tllist >= 1.0.1** privately, but its `tllist.pc` is missing: even ordinary `pkg-config --cflags/--libs fcft` fails, so install the matching tllist development/pkg-config files (packaging varies). Do not fabricate metadata or assume static linking is required to encounter this. The fonts include monospace and Noto Color Emoji; bar volume control uses `wpctl`. Check fonts and dependencies on the target.

Runtime depends on choices: seatd/libseat or a working logind-compatible seat backend (e.g. elogind), accessible GPU/DRM and input devices, private `XDG_RUNTIME_DIR`, D-Bus (`dbus-run-session` when needed), kitty and wmenu for configured commands. Scripts additionally use grim, slurp, wl-clipboard, wmenu, pass/pass-otp and GPG as relevant; swaybg is optional. Other helpers use fd, kitty/micro, yazi, zathura, cmus-remote, dmenu_path/stest, sudo, wpctl and other programs as described in [session docs](../session/README.md). Install only the desired integrations and their providers. X11 `slstatus` does not automatically feed a Wayland bar.

## Build and stage

**Observed blocker at `6678ad9`:** `make test` passed the three C test executables and 19 Python tests (one skipped), but ordinary `make` failed on this host. Besides missing `tllist.pc`, `dwl.c` uses undeclared `TAGCOUNT` in `shiftview` and `shifttag`. Installing dependencies alone therefore does not fix this snapshot; an implementation fix and successful combined build are needed before staging. The isolated bar branch was built and headless foot worked; neither proves this snapshot builds or a target desktop session. The user reports that a later integrated build succeeded warning-free using a scratch-only dynamic fcft `tllist.pc` metadata workaround; three C tests and 19 Python tests passed, and combined headless dwl with real foot exited 0 (as did the compositor). Its revision was not supplied, Xwayland was unavailable, and no interactive behavior was tested. Install the real dependency rather than relying on scratch metadata for deployment.

From the intended checkout (not a concurrently edited worktree):

```sh
git rev-parse HEAD
git status --short
make
make test
python -m unittest discover -s tests -v
```

`make` creates an untracked `config.h` from `config.def.h` only if missing. Review and retain it before cleaning or rebuilding. Use `make clean && make` after changing compile flags; **clean removes generated binaries and protocol headers**. Tests exercise geometry and mocked scripts, not a compositor session. For an isolated staged installation without overwriting existing files:

```sh
mkdir -p "$HOME/dwl-stage"
make DESTDIR="$HOME/dwl-stage" PREFIX=/usr/local install
```

This writes `dwl`, its man page and `dwl.desktop` under `$HOME/dwl-stage/usr/local/`. It does **not** install `session/bin`, templates or dependencies. Stage is not automatically on PATH and its desktop file is not registered. For a real installation choose a dedicated prefix and review the exact `make -n PREFIX=... install` output; the install recipe removes/replaces the target `bin/dwl`. Never overwrite an existing executable, manual or session entry without backing it up. `dwl.desktop` invokes `dwl` directly, not the experimental launcher; do not assume a display manager will run session initialization.

## Non-systemd session and trial

Do not assume systemd user services. Set up a real seat backend and D-Bus session using the target distribution's service manager and login policy. The login manager should provide an existing, owned, private `XDG_RUNTIME_DIR`; the launcher only checks that the directory exists, not ownership or permissions. Verify the bus is reachable. NVIDIA users must check driver/wlroots support and DRM modesetting on the actual machine; the audit could not establish the `nvidia_drm` modeset value. Do not copy X11 output names or X keycodes directly.

Keep the X11 session intact. On a free VT, use the actual fish login environment, put the chosen dwl executable and `session/bin` ahead of the old helper directory in that shell's PATH, and run `dwl-session`. Its nested-session guard rejects DISPLAY, WAYLAND_DISPLAY or WAYLAND_SOCKET; don't unset them within an active graphical session to bypass it. It exports session identity and calls `dwl -s dwl-session-start`, wrapping it with `dbus-run-session` if no bus address is set. The startup hook imports available Wayland environment into D-Bus without `--systemd`, updates GPG TTY and optionally starts swaybg. DISPLAY may arrive later with XWayland, so activated X11 services may require a later environment update. A pre-existing bus or services may retain stale values. The hook keeps its process group alive; independently daemonized children are not guaranteed to be cleaned up. No idle daemon or KDE Connect is started.

The fish login template is optional and must replace, not duplicate, the existing login file; X11 remains default and `DWL_AUTO_START=1` opts in. If opted-in startup fails, `exec` ends the shell, not automatic fallback. See [session docs](../session/README.md) before installing any template.

## Portals and screen sharing

Install `xdg-desktop-portal` and a backend compatible with the target compositor, wlroots version and desired capture protocol; route screen-cast requests to that backend according to its own configuration. Ensure the correct session bus, `XDG_CURRENT_DESKTOP`, `XDG_SESSION_TYPE` and `WAYLAND_DISPLAY` reach activation, and restart/relaunch stale portal processes using the actual service manager. This source advertises screencopy and ext image capture protocols, but protocol presence does not prove a portal/backend works. Test a real browser/application sharing a selected output and window, consent/selection, audio if needed, cancellation and stopping. Backend selection, permissions and XWayland behavior remain unverified.

## Manual acceptance checklist

Run on each real desktop/laptop target, with an alternate VT and X11 recovery available; record actual results instead of inferring success from mocks.

- Seat, D-Bus, GPU, session start/exit/relogin, cleanup and native client launch; verify non-systemd machine separately. Check Wayland connector, 2560×1440/refresh if supported, scaling, monitor hotplug and fullscreen; check NVIDIA modeset where applicable.
- Verify `us`/`altgr-intl`, physical Super remap and all key/mouse bindings against the [audit](dwm-source-audit.md), including keyboard-layout-dependent symbols. Test nine tags, combined tags, previous/all views, multiple monitors, zoom, focus, fullscreen, floating, sticky and scratchpad across tag/monitor transitions. Compare each layout, geometry, gap and smart-gap setting to dwm.
- Exercise Gimp and kitty rules using native app IDs and XWayland classes; test terminal-child swallowing, focus, stacking and fullscreen. Test XWayland startup, X11 clients, bidirectional clipboard and mixed native/X11 copy/paste.
- Verify the integrated bar: tags incl. vacant/urgent, layout, title, clock/status, all clicks, tag scrolling, title/status volume scrolling, root toggle, multi-output and fullscreen. Check font fallback and screen scaling. Record all discrepancies.
- Screenshots full, area, cancel, save, collision and multiple monitors; PNG MIME and native/X11 clipboard. Test OTP cancellation and secrecy, clipboard history/lifetime; notes, cheatsheets, directories, music and launchers. Test the `passmenu` and `bemoji` wrappers and their installed backends; passmenu typing is unsupported. For power menus test only up to cancellation/negative confirmation; never actually shut down, reboot or kill a process during these checks.
- Wallpaper crop, absence of unintended blanking, audio/brightness, KDE Connect, GPG, notifications/polkit if needed and portal sharing/stop. Check cleanup and absence of duplicate daemons after exit.

## Rollback

Exit dwl (default Super+Shift+q), switch back to the untouched X11 VT or log in and launch the original X11 session. If the optional fish template was installed, remove `DWL_AUTO_START` from its persistent environment or restore the backed-up login file from another VT; do not rely on automatic fallback after an opted-in failure. Remove the test-only PATH override and restore any files explicitly replaced from their backups. If you installed into a dedicated prefix, inspect `make -n PREFIX=/your/prefix uninstall` first: uninstall removes the binary, man page and desktop entry at that prefix without checking who owns them. Remove only files you installed; do not uninstall a shared prefix blindly. Delete the staging directory only after checking its contents. Original X11 configuration and executables should remain untouched throughout.
