# dwl

Personal build of dwl 0.9 for wlroots 0.20. See [dependencies and installation](docs/install.md) before building.

```sh
./install.sh
```

Choose **1** for desktop (`bright`), **2** for laptop (`brightnessctl`) or **q** to quit. The installer remembers the profile locally, builds as your user, then uses sudo or doas for installation under `/usr/local`. Start or restart the session manually with `startdwl` from a local login.

For a build without installation, run `./install.sh --build-only`. To edit shared bindings, change `config.h`. The [machine headers](config/) define brightness shortcuts. The standard `make`, `make test` and `sudo make install` workflow remains available.

- [Feature matrix](docs/feature-parity.md), [native acceptance checklist](docs/native-test-checklist.md), [hardware notes](docs/native-test-hardware.md)
- [Session and user overrides](session/README.md), [foot](docs/foot.md), [keyboard configuration](docs/keyboard-config.md)
- [Intel reconstruction and private backup](docs/intel-reconstruction.md)
- [dwm source audit](docs/dwm-source-audit.md), [X11 session audit](docs/x11-session-audit.md), [swallowing](SWALLOW.md), [sanitizer stress](docs/sanitizer-stress.md)
- [Manual](dwl.1); upstream base `98bea2c27f99c549023fb394bfd983a439d8ccb9`. See Git history for local changes.

Based on [dwl](https://codeberg.org/dwl/dwl), [wlroots](https://gitlab.freedesktop.org/wlroots/wlroots), and [dwm](https://dwm.suckless.org/). License files are in the repository.
