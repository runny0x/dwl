# Build, install and test

Run `./install.sh` as a regular user with GNU make. Select desktop (1) or laptop (2). The script checks build dependencies, recompiles dwl and runs the existing install target with sudo or doas. It does not install packages or start a session. Existing files in the installation prefix can be overwritten.

```sh
./install.sh --build-only laptop  # build for the T480 without elevation
./install.sh desktop              # build and install for the desktop
```

The selection lives in `.dwl-profile.h` in this checkout, survives `make clean` and stays out of Git and source archives. Plain `make` defaults to desktop on a fresh checkout. Run the installer again to switch. The brightness commands are external. Desktop uses `bright`, laptop uses `brightnessctl`. A missing command only triggers a warning.

A build and headless tests do not establish native GPU, seat, input, clipboard, portal or multi-monitor behavior. See the [feature matrix](feature-parity.md), [native checklist](native-test-checklist.md) and [renderer-loss limitation](renderer-loss.md).

## Dependencies

The Makefile requires a C compiler, make, pkg-config, wayland-scanner and the Wayland protocol XMLs (including staging cursor-shape and ext-image-copy-capture), `wayland-server`, `xkbcommon`, `libinput`, `pixman-1`, `fcft`, and `wlroots-0.20`. fcft's package metadata also requires tllist. XWayland is enabled in `config.mk`: building requires `xcb` and `xcb-icccm` and wlroots built with XWayland; running X11 applications requires the Xwayland executable. To omit support explicitly: `make XWAYLAND= XLIBS=`.

For Arch, the following package names were checked against the configured package databases; versions and availability may change. Review the transaction and follow Arch's full-upgrade guidance; do not perform a partial upgrade:

```sh
sudo pacman -Syu --needed base-devel pkgconf git python \
  wlroots0.20 wayland wayland-protocols libinput libxkbcommon pixman fcft tllist \
  libxcb xcb-util-wm xorg-xwayland
# Session tools used by the default configuration
sudo pacman -Syu --needed foot fish wmenu grim slurp wl-clipboard swaybg dbus
pkg-config --modversion wlroots-0.20 wayland-server xkbcommon libinput pixman-1 fcft tllist wayland-protocols
pkg-config --cflags --libs wlroots-0.20 fcft xcb xcb-icccm
```

A usable seat provider (logind or seatd/libseat), private owned `XDG_RUNTIME_DIR`, compatible GPU driver, fonts and a D-Bus session are also needed. Other bindings and scripts call optional programs including `wpctl`, `mpc`, `pass`, `pass-otp`, `bemoji`, `tmux-menu`, `micro` and a browser; install only the integrations you use. `xdg-desktop-portal`, a suitable backend, PipeWire and configuration are optional for screen sharing; installation alone does not demonstrate it works. Artix/Gentoo users should check their own repository versions, seat service and init integration; no tested recipe is claimed.

Use the graphics drivers and seat configuration appropriate to your machine. The profile only changes brightness bindings. See [hardware notes](native-test-hardware.md).

## Manual build and install

```sh
git status --short
# Edit config.h and, if needed, config.mk/config/machine*.h
make
make test
sudo make install
```

`config.h` is tracked, not generated from `config.def.h`. Rebuild after edits; restart dwl to apply them. Changes to compiler flags are not tracked by make, so run `make clean && make` when changing them. The default prefix is `/usr/local`; `make PREFIX=/chosen/prefix` and `sudo make PREFIX=/chosen/prefix install` must use the same prefix. `DESTDIR` is for packaging/staging, not a runtime prefix. Installation can overwrite files in that prefix, including the desktop entry and helpers; inspect the Makefile and existing destinations first. `make uninstall` removes those paths without tracking ownership or modifications: use the same prefix, and do not run it blindly on a shared installation.

## Replace an older private bundle

An older trial may have its own `dwl`, launcher and helper scripts under a private prefix (for example `~/dwl-test/bin`), plus user autostart and shell PATH entries. The new make install does not remove any of these. Exit the old session; inspect `command -v dwl startdwl` and your shell/login PATH and autostart files. Back up or remove only the old bundle and references you recognize, including any old desktop entry, after preserving personal modifications. Avoid deleting user configs or unrelated executables. If an old manifest-based installer exists in the old checkout, its own uninstall may assist, but inspect preserved files yourself. Start the new installed `startdwl` by absolute path initially and confirm which binary and helpers your PATH resolves. The launcher prepends its own installed bin directory during the session.

## User config and manual launch

`startdwl` uses an existing `${XDG_CONFIG_HOME:-$HOME/.config}/dwl/autostart` in preference to the installed `PREFIX/share/dwl/autostart`; an existing override must be executable. Copy the installed default there to customize it, preserving any existing file. With the intended install layout, `startdwl` prepends `PREFIX/share/dwl/xdg` to `XDG_CONFIG_DIRS`, and `PREFIX/share` to `XDG_DATA_DIRS`. Therefore foot can use the installed `PREFIX/share/dwl/xdg/foot/foot.ini` as a system fallback; a user `foot/foot.ini` takes precedence. Fish loads the installed vendor conf `PREFIX/share/fish/vendor_conf.d/dwl-foot.fish` according to its normal configuration rules. See [foot](foot.md) and [session](../session/README.md) for overrides and duplicate-hook precautions. No files are automatically copied into your home.

From a local seat login, after saving work and checking the runtime directory, run `startdwl` manually. It refuses an inherited graphical display, reuses an existing D-Bus address or runs `dbus-run-session`, and discards dwl status stdout while leaving stderr visible. It does not force a DRM backend or record a session log. Default Super+Shift+q exits. It does not sandbox daemons or guarantee recovery after GPU failure. Do not enable automatic login or start a session as part of testing.

## Restoring a checkout

Clone the repository and select the profile again with `./install.sh`. Git tracks `config.h` and both machine templates. The selection, user autostart, personal foot and fish settings, and external helpers such as `bright` and `tmux-menu` need separate setup. Keep private data and credentials in a separate backup.

## Tests and acceptance

`make test` includes C and Python regression tests, including a real pixman renderer-loss signal test; an intentional child assertion in that test is expected. `make scratch-geometry-test`, `make pinentry-headless-test`, and `make sanitizer-stress` are separate optional headless tests with additional dependencies; see their sources and [sanitizer notes](sanitizer-stress.md). Tests may start isolated headless compositors/clients but do not start a native session. The renderer test does not simulate a real GPU failure. Historical test results do not prove this checkout passes: run the tests and report actual output.

Use the [native checklist](native-test-checklist.md) for manual verification on each machine. Screenshot bindings use `dwl-screenshot`: Print copies a full capture, Shift+Print copies an area, and Ctrl+Print saves clipboard PNG to `~/pictures/screenshots`; dependencies are grim, slurp and wl-clipboard. Test cancellation, image MIME, collisions and multiple outputs manually. Never perform actual power actions during menu tests.
