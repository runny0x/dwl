# Keyboard and machine configuration

`config.h` is tracked and contains shared bindings. Edit it directly, then rebuild, install and restart. Select the desktop template (default) or build with `make CPPFLAGS=-DDWL_LAPTOP`. Make does not track changes to command-line flags, so run `make clean` before changing profile. Templates in `config/` define browser, private flag, power menu and brightness bindings. Edit them for the target; commands resolve via PATH.

Print copies a full capture, Shift+Print copies a selected area, and Ctrl+Print saves clipboard PNG via `dwl-screenshot`; install its grim, slurp and wl-clipboard dependencies. Audio uses wpctl; media keys use mpc. External menu, terminal, browser and brightness commands are separate dependencies.

Mod+comma/period control mpc; Mod+Ctrl+comma/period focus monitors, and Mod+Shift+comma/period move clients between monitors. Shifted tag masks wrap over nine tags. Mod+Left/Right and Mod+j/k focus clients; Shift+j/k/v push the focused client and Mod+v focuses first. Mod+Shift+backslash and root middle-click toggle the bar. Live keyboard, menu, brightness, screenshots and multi-monitor behavior still need validation.
