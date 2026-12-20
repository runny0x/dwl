# Keyboard and machine configuration

`config.h` is tracked and contains shared bindings. Edit it directly, then rebuild, install and restart. Run `./install.sh` to choose a profile. Desktop maps XF86AudioPrev/Stop to `bright up/down`. Laptop maps the brightness keys to `brightnessctl` in 3% steps. Both use Firefox, `my-menu-run`, `notesmenu` and `powermenu`.

Print copies a full capture, Shift+Print copies a selected area, and Ctrl+Print saves clipboard PNG via `dwl-screenshot`; install its grim, slurp and wl-clipboard dependencies. Audio uses wpctl; media keys use mpc. External menu, terminal, browser and brightness commands are separate dependencies.

Mod+comma/period control mpc; Mod+Ctrl+comma/period focus monitors, and Mod+Shift+comma/period move clients between monitors. Shifted tag masks wrap over nine tags. Mod+Left/Right and Mod+j/k focus clients; Shift+j/k/v push the focused client and Mod+v focuses first. Mod+Shift+backslash and root middle-click toggle the bar. Live keyboard, menu, brightness, screenshots and multi-monitor behavior still need validation.

Ctrl+Space opens `my-menu-run` with `wmenu-run`. Set `DWL_MENU_BACKEND=fuzzel` before starting dwl to use Fuzzel's centered fuzzy picker. This mode requires Fuzzel 1.11 or newer and `dmenu_path`. It runs the selected or typed command through `/bin/sh -c`. Other menus still use wmenu.
