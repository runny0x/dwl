# Build, installation, trial and rollback

For a clean Intel desktop without a working graphical session, start with the [Intel reconstruction guide](intel-reconstruction.md). Its Arch/systemd choice is explicitly an assumption, and it covers source backup before reformat. The older host-specific notes below are not evidence about the new Intel system.

These instructions apply to the integrated source based on upstream `98bea2c27f99c549023fb394bfd983a439d8ccb9`. They do not alter your running X11 session. Read [session/README.md](../session/README.md) for precise launcher and script semantics and [feature parity](feature-parity.md) before deciding to switch.

## Dependencies

Install compiler and development headers, `make`, `pkg-config`, `wayland-scanner`, `wayland-protocols`, Wayland server, libinput, xkbcommon and wlroots **0.20**, built with the required libinput/backend support. The Makefile asks for `wayland-server xkbcommon libinput pixman-1 fcft` and `wlroots-0.20`; it generates headers from the installed protocol XML and the bundled XML. Local wlroots was 0.20.2; this is an observed version, not a guarantee for other hosts. Protocol XML must include staging ext-image-copy-capture and cursor-shape. Package names vary by distribution. Inspect with:

```sh
pkg-config --modversion wlroots-0.20 wayland-server xkbcommon libinput pixman-1 fcft tllist wayland-protocols
pkg-config --variable=wayland_scanner wayland-scanner
```

This source's `config.mk` **enables XWayland** (`XWAYLAND=-DXWAYLAND`, `XLIBS=xcb xcb-icccm`): install their development packages, a wlroots build with XWayland support and the **Xwayland executable at runtime**. To build without it explicitly override both variables: `make XWAYLAND= XLIBS=`. A disabled or missing Xwayland prevents X11-only clients; compiling support alone does not establish that it starts or that clipboard bridging works.

The integrated bar requires **fcft** and **pixman-1** through pkg-config. On Arch, install **tllist >= 1.0.1** as well: the fcft pkg-config metadata depends on it. The user has since installed the missing dependencies, and normal `pkg-config --cflags --libs fcft wlroots-0.20` succeeds locally. The fonts include monospace and Noto Color Emoji; bar volume control uses `wpctl`. Check fonts and dependencies on the target.

Runtime depends on choices: seatd/libseat or a working logind-compatible seat backend (e.g. elogind), accessible GPU/DRM and input devices, private `XDG_RUNTIME_DIR`, D-Bus (`dbus-run-session` when needed), standalone foot and wmenu for configured commands. Scripts additionally use grim, slurp, wl-clipboard, wmenu, pass/pass-otp and GPG as relevant; swaybg is optional. Other helpers use fd, `dwl-foot`/micro, yazi, zathura, cmus-remote, dmenu_path/stest, sudo, wpctl and other programs as described in [session docs](../session/README.md). The session terminal helpers require the project `dwl-foot` wrapper and foot on PATH. Install only the desired integrations and their providers. X11 `slstatus` does not automatically feed a Wayland bar.

## Arch Linux package prerequisites

These are manual, privileged operations: review them and the package-manager transaction before accepting. They have not been run by this project. On the audited Arch host, the configured package databases listed the packages below; no database refresh or system upgrade is performed by these commands. On a stale rolling-release system, resolve repository synchronization according to the distribution's guidance before installing; avoid unsupported partial upgrades. No graphics driver is replaced intentionally, but always check pacman's proposed transaction.

```sh
# Minimum missing build dependency on the audited host
sudo pacman -S --needed tllist
# X11 application compatibility and core Wayland test helpers
sudo pacman -S --needed xorg-xwayland wmenu grim slurp wl-clipboard swaybg
# Optional screen sharing and Fuzzel launcher (configuration still required)
sudo pacman -S --needed xdg-desktop-portal xdg-desktop-portal-wlr fuzzel
```

For a clean Arch install, the additional build packages include `base-devel`, `pkgconf`, `wlroots0.20`, `wayland`, `wayland-protocols`, `libinput`, `libxkbcommon`, `pixman`, `fcft`, `tllist`, `xcb-util-wm`, `git` and `python`. Install a suitable terminal (configured default: foot), font packages, a D-Bus implementation, a seat provider and the appropriate distribution Mesa stack for the actual GPU. Versions observed locally include wlroots 0.20.2-1, fcft 3.3.3-1, tllist 1.1.0-2 and wayland-protocols 1.50-1; a rolling distribution is not an immutable lockfile. Verify with `pkg-config --cflags --libs fcft wlroots-0.20` before `make`. The compiler and `wayland-scanner` are needed as well. XWayland is optional to the compositor build but required for X11-only applications.

## Artix and Gentoo

Artix package availability and exact version matching depend on enabled repositories. Check `pacman -Si wlroots0.20 fcft tllist` and install the equivalents from your enabled repositories with explicit approval; do not assume Arch repository binaries are suitable for Artix. Configure one supported seat backend and D-Bus through the chosen init system. Gentoo users should consult current distribution packages and USE flags for wlroots 0.20, Wayland, XWayland, libseat and the selected seat backend. Neither distribution has been exercised by this project; do not treat these notes as a tested package recipe.

## Build and stage

**Build evidence:** the combined source built and passed tests with wlroots 0.20.2 and genuine tllist package metadata supplied separately because the host lacked the development metadata. Install the real tllist development dependency for normal builds. A real foot client and both native and Xwayland clients ran headlessly with clean shutdown. These tests do not establish interactive or hardware-session parity.

Nested X11 testing on this host was attempted: the pixman renderer failed to create an allocator; the default GLES2 renderer reported EGLImage/FBO errors and crashed. Unmodified dwl 0.9 also crashed with the default X11 backend here. This does not establish a general cause or standalone-session compatibility; do not rely on nested X11 testing until the renderer/backend issue is resolved.

From the intended checkout (not a concurrently edited worktree):

```sh
git rev-parse HEAD
git status --short
make
make test
python -m unittest discover -s tests -v
```

`make` creates an untracked `config.h` from `config.def.h` only if missing. Review and retain it before cleaning or rebuilding. Use `make clean && make` after changing compile flags; **clean removes generated binaries and protocol headers**. Tests exercise geometry and mocked scripts, not a native compositor session.

Install into a dedicated user-owned prefix (no sudo):

```sh
python3 install.py --prefix "$HOME/dwl-test" install
# After testing, using a checkout with this installer:
python3 install.py --prefix "$HOME/dwl-test" uninstall
```

The entry installs the already-built binary, session helpers, launcher and manual; it does not install dependencies, register a desktop session, alter login files or start anything. It refuses existing target files and symlink components, records checksums and permission bits, and allows an identical repeat install. To change the binary, uninstall first and reinstall; files changed in content or permissions are preserved on uninstall and require manual inspection. Uninstall uses the manifest's validated paths, not the current helper list. Old checksum-only manifests lack permission information: uninstall preserves all surviving files and removes the manifest; inspect and remove those files manually. A repeat install with an old manifest is refused. Directories and session logs remain. Choose a prefix not shared with another installation. The legacy upstream `make install`/`make uninstall` can overwrite or remove files and should not be used for this trial.

Use only a dedicated prefix and trusted ancestor directories; non-sticky group/world-writable directories and directories owned by other users are refused. Checks are path-based, not an atomic directory-descriptor walk: they do **not** protect against concurrent renames, symlink swaps, or file changes by another process (including one running as the same user). Do not run while any other process can change the prefix or its ancestors, including privileged processes; stop and inspect the tree if that cannot be assured. Sticky directories are accepted only under this same no-concurrent-modification assumption. Do not run this installer with sudo.

A previous machine-local trial was prepared under the checkout's ignored `.trial/` directory; it is not tracked and will not exist in a fresh clone. Recreate it explicitly using `python3 install.py --prefix "$PWD/.trial" install` after building, if desired. From that repository directory the corresponding TTY command is `./.trial/bin/dwl-tty`. Before updating its binary, uninstall it using `python3 install.py --prefix "$PWD/.trial" uninstall` from the checkout, then reinstall. The helper is deliberately conservative about changed files; inspect any preserved files rather than deleting them automatically.

## Non-systemd session and trial

Do not assume systemd user services. Set up a real seat backend and D-Bus session using the target distribution's service manager and login policy. The login manager should provide an existing, owned, private `XDG_RUNTIME_DIR`; the launcher only checks that the directory exists, not ownership or permissions. Verify the bus is reachable. NVIDIA users must check driver/wlroots support and DRM modesetting on the actual machine; the audit could not establish the `nvidia_drm` modeset value. Do not copy X11 output names or X keycodes directly.

Keep the X11 session intact. Manually switch to a separate free Linux VT (for example Ctrl+Alt+F3, if free), log in as the same user, and run `"$HOME/dwl-test/bin/dwl-tty"`. Do not launch it in an active graphical session or unset display variables to bypass the guard. The launcher requires a VT, forces wlroots' native DRM/libinput backends (not nested), prepends only its private helpers to the child PATH, and writes stdout/stderr to a private per-run log under `${XDG_STATE_HOME:-$HOME/.local/state}/dwl-test/`; its path is printed before startup and on return. Logs may contain sensitive details. It returns the compositor exit status. The trial launcher discards an inherited session bus address and requires `dbus-run-session` to create a separate bus; the hook imports Wayland environment there without `--systemd`, updates GPG TTY and optionally starts swaybg. Other inherited services and files are not sandboxed. Independently daemonized children are not guaranteed to be cleaned up. No idle daemon or KDE Connect is started.

Recovery: Super+Shift+q exits dwl; alternatively switch back to the original X11 VT with Ctrl+Alt+F<number> (or another free VT to investigate). Keep track of that VT before starting. If the screen is unusable, switch VT, log in, inspect the printed log location and terminate only the trial compositor if needed. No automatic GPU/seat recovery is guaranteed. NVIDIA DRM modesetting and proprietary driver support must be verified by the user; no driver or kernel settings are changed. Intel is a separate future hardware test.

The fish login template is optional and must replace, not duplicate, the existing login file; X11 remains default and `DWL_AUTO_START=1` opts in. If opted-in startup fails, `exec` ends the shell, not automatic fallback. See [session docs](../session/README.md) before installing any template.

## Portals and screen sharing

Install `xdg-desktop-portal` and a backend compatible with the target compositor, wlroots version and desired capture protocol; route screen-cast requests to that backend according to its own configuration. Ensure the correct session bus, `XDG_CURRENT_DESKTOP`, `XDG_SESSION_TYPE` and `WAYLAND_DISPLAY` reach activation, and restart/relaunch stale portal processes using the actual service manager. This source advertises screencopy and ext image capture protocols, but protocol presence does not prove a portal/backend works. Test a real browser/application sharing a selected output and window, consent/selection, audio if needed, cancellation and stopping. Backend selection, permissions and XWayland behavior remain unverified.

## Manual acceptance checklist

Run on each real desktop/laptop target, with an alternate VT and X11 recovery available; record actual results instead of inferring success from mocks.

- Seat, D-Bus, GPU, session start/exit/relogin, cleanup and native client launch; verify non-systemd machine separately. Check Wayland connector, 2560×1440/refresh if supported, scaling, monitor hotplug and fullscreen; check NVIDIA modeset where applicable.
- Verify `us`/`altgr-intl`, physical Super remap and all key/mouse bindings against the [audit](dwm-source-audit.md), including keyboard-layout-dependent symbols. Test nine tags, combined tags, previous/all views, multiple monitors, zoom, focus, fullscreen, floating, sticky and scratchpad across tag/monitor transitions. Compare each layout, geometry, gap and smart-gap setting to dwm.
- Exercise Gimp and foot rules using native app IDs and XWayland classes; test terminal-child swallowing, focus, stacking and fullscreen. Test XWayland startup, X11 clients, bidirectional clipboard and mixed native/X11 copy/paste.
- Verify the integrated bar: tags incl. vacant/urgent, layout, title, clock/status, all clicks, tag scrolling, title/status volume scrolling, root toggle, multi-output and fullscreen. Check font fallback and screen scaling. Record all discrepancies.
- Screenshots full, area, cancel, save, collision and multiple monitors; PNG MIME and native/X11 clipboard. Test OTP cancellation and secrecy, clipboard history/lifetime; notes, cheatsheets, directories, music and launchers. Test the `passmenu` and `bemoji` wrappers and their installed backends; passmenu typing is unsupported. For power menus test only up to cancellation/negative confirmation; never actually shut down, reboot or kill a process during these checks.
- Wallpaper crop, absence of unintended blanking, audio/brightness, KDE Connect, GPG, notifications/polkit if needed and portal sharing/stop. Check cleanup and absence of duplicate daemons after exit.

## Rollback

Exit dwl (default Super+Shift+q), switch back to the untouched X11 VT or log in and launch the original X11 session. Run `python3 install.py --prefix "$HOME/dwl-test" uninstall` using this installer; inspect any reported preserved files and remove them only if appropriate. Logs and directories remain. The trial does not modify fish login; if you independently installed an optional template, restore its backup from another VT. Never run the legacy make uninstall on a shared prefix.
