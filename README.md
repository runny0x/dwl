# dwl

Personal build of dwl 0.9 for wlroots 0.20. See [dependencies and installation](docs/install.md) before building.

```sh
./install.sh
```

Choose **1** for desktop (`bright`), **2** for laptop (`brightnessctl`) or **q** to quit. The installer remembers the profile locally, builds as your user, then uses sudo or doas for installation under `/usr/local`. Start or restart the session manually with `startdwl` from a local login.

For a build without installation, run `./install.sh --build-only`. To edit shared bindings, change `config.h`. The [machine headers](config/) define brightness shortcuts. The standard `make`, `make test` and `sudo make install` workflow remains available.

## Configuration and testing

- [Keyboard and machine profiles](docs/keyboard-config.md), [session overrides](session/README.md), [foot](docs/foot.md)
- [Manual](dwl.1), [terminal swallowing](SWALLOW.md), [renderer loss](docs/renderer-loss.md)
- [Session checks](docs/native-test-checklist.md), [sanitizer stress test](docs/sanitizer-stress.md)

Based on [dwl](https://codeberg.org/dwl/dwl), [wlroots](https://gitlab.freedesktop.org/wlroots/wlroots), and [dwm](https://dwm.suckless.org/). License files are in the repository.
