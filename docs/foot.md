# Standalone foot terminal

The normal `make install` places example resources at `PREFIX/share/dwl/foot.ini` and `PREFIX/share/dwl/foot-osc133.fish` (default prefix `/usr/local`). It does not write user configuration. To use these settings, copy `foot.ini` to `${XDG_CONFIG_HOME:-$HOME/.config}/foot/foot.ini` and, optionally, copy the fish file to `${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/foot-osc133.fish`. Create the directories as needed; inspect and preserve any existing files rather than overwriting them. Without these opt-ins, foot and fish use their existing configuration.

The example selects fish, a Vesper-like palette, monospace 11.5pt, and Ctrl+Shift+h/j/k/l scrolling. Ctrl+Shift+y uses `wl-copy` via `pipe-command-output`, requiring `wl-clipboard` and the optional fish OSC 133 hook. The hook applies only to interactive fish in foot; duplicate third-party OSC hooks can interfere. Full-screen programs and background output may not produce a useful last-output region.

Bindings launch standalone `foot`, not a shared server. Normal windows use foot's default app ID; scratchpad windows use `--app-id=spterm`. Compositor shortcuts start in `$HOME`, while directory-selection helpers preserve the selected directory. Ensure `foot`, `fish`, and `wl-copy` are installed. An existing `config.h` must be updated from `config.def.h` and rebuilt to change bindings. The legacy `install.py` and its wrapper-based workflow remain separate from this standard installation.

Check the installed example with `foot --check-config --config PREFIX/share/dwl/foot.ini`. Stub and unit tests do not replace interactive visual, keybinding, clipboard, or hardware checks.
