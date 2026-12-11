# dwl migration

An experimental, opt-in migration of a customized dwm/X11 desktop to dwl, a wlroots Wayland compositor. This is **not yet a verified replacement**: source ports and mocked tests do not establish live parity, hardware compatibility, screen sharing or safe operation on a non-systemd machine. Keep your existing X11 session and a recovery VT.

## Start here

- [Reconstruct and start on the Intel workstation](docs/intel-reconstruction.md)
- [Build, dependencies, installation and rollback](docs/install.md)
- [Feature-by-feature parity and remaining work](docs/feature-parity.md)
- [Opt-in session, scripts and limitations](session/README.md)
- [Original dwm audit and complete bindings](docs/dwm-source-audit.md); [X11 session audit](docs/x11-session-audit.md)
- [Current hardware and safe TTY recovery](docs/native-test-hardware.md); [native acceptance checklist](docs/native-test-checklist.md)
- [C lifecycle review](docs/c-lifecycle-review.md); [sanitizer stress test](docs/sanitizer-stress.md)
- [dwl manual](dwl.1) (`man ./dwl.1`)

## Revision and scope

The upstream base is dwl 0.9 at **`98bea2c27f99c549023fb394bfd983a439d8ccb9`**, tested with wlroots **0.20.2**. `git log --oneline 98bea2c..HEAD` shows local changes; `git rev-parse HEAD` identifies your checkout. The built-in bar derives from PR 692 (`647f2e0`, `a5c8000` and follow-ups); terminal swallowing is a custom port described in [SWALLOW.md](SWALLOW.md).

The combined build and automated tests passed with wlroots 0.20.2 and genuine tllist package metadata. Install the tllist development dependency for normal builds. Headless checks do not establish interactive or hardware parity. See [build status](docs/install.md) before attempting a session.

Dwl is configured at compile time in `config.h`, initially copied from `config.def.h` by `make`. Editing the defaults after `config.h` exists does not update it. Rebuild and restart the entire compositor session to apply changes. The tracked default has Super as Mod, nine tags, standalone foot and wmenu-run; see `config.def.h` for actual keys. Some audited bindings and desktop integrations are absent or differ. Native and XWayland app identifiers can differ.

## Trial

Follow [installation and recovery](docs/install.md), then manually start the private `dwl-tty` launcher from a separate free VT. It forces native DRM/libinput, creates a separate D-Bus session and captures a per-run log; it does not change the default login. Hardware operation is unverified. Review the [manual test checklist](docs/install.md#manual-acceptance-checklist) before switching.

Dwl is derived from [upstream dwl](https://codeberg.org/dwl/dwl), based on [wlroots](https://gitlab.freedesktop.org/wlroots/wlroots), and inspired by [dwm](https://dwm.suckless.org/). License files are in the repository.
