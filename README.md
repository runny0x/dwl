# dwl migration

A customized dwl 0.9 / wlroots 0.20 Wayland compositor and desktop, migrating workflows from dwm. Configuration is the tracked `config.h`: edit it, run `make`, then `sudo make install` and restart the session. There is no custom installer. See [installation](docs/install.md) for dependencies, prefix, user configuration and safe replacement of an earlier private install.

Start manually with `startdwl` from a local login with a working seat and runtime directory; installation and tests do not automatically start a native session. Keep the existing desktop available. A native session has been reported on the current NVIDIA machine, but complete feature parity and real GPU-loss cleanup are **not established**. The future Intel workstation is a separate, unverified target. Renderer loss currently requests session termination, not proven recovery; see [renderer loss](docs/renderer-loss.md).

- [Feature matrix](docs/feature-parity.md), [native acceptance checklist](docs/native-test-checklist.md), [hardware notes](docs/native-test-hardware.md)
- [Session and user overrides](session/README.md), [foot](docs/foot.md), [keyboard configuration](docs/keyboard-config.md)
- [Intel reconstruction and private backup](docs/intel-reconstruction.md)
- [dwm source audit](docs/dwm-source-audit.md), [X11 session audit](docs/x11-session-audit.md), [swallowing](SWALLOW.md), [sanitizer stress](docs/sanitizer-stress.md)
- [Manual](dwl.1); upstream base `98bea2c27f99c549023fb394bfd983a439d8ccb9`. See Git history for local changes.

Based on [dwl](https://codeberg.org/dwl/dwl), [wlroots](https://gitlab.freedesktop.org/wlroots/wlroots), and [dwm](https://dwm.suckless.org/). License files are in the repository.
