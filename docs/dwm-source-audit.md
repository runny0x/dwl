# DWM source audit for DWL migration

## Scope and evidence
- Actual source: `/home/mattia/src/dwm`, clean Git tree at `4d56247`, configured version 6.5; installed executable `/usr/local/bin/dwm`. The untracked local `config/keys-machine.h` symlink selects `keys-desktop.h`. Installed binary strings include `firefox`, `wdmenu-sys`, and `maimpick` commands, consistent with desktop profile; this does not prove exact binary/source identity or running process identity. No original files changed.
- Read `config.h`, all machine/common headers, `dwm.c` behavior, `vanitygaps.c`, `shiftview.c`, session startup, and bound helper scripts. Patches are integrated, not separate patch files. `config.def.h` is not the active config; `transient.c` is a standalone test, not part of SRC. The feature inventory below describes implementation, not a verified exhaustive comparison to upstream.

## Behavior and integrated patches
- Nine numeric tags plus one scratchpad bit. Clients can have multiple tags; view can combine tags, switch to previous tagset (both Mod+Tab and Mod+backslash), view/tag all. Note `TAGMASK` includes scratchpad bit: all-tags view and tag include that bit, not just 1–9. Tag changes are persisted in `_NET_CLIENT_INFO` with monitor number, recovered at manage time. Both shift helpers rotate masks, not occupied tags; `shiftview` excludes scratchpad from input but masks with TAGMASK including scratchpad, so edge rotation may leak a scratch bit. `shifttag` also includes scratch bit. See `shiftview.c:7-55`, `dwm.c:1886,2316`.
- Scratchpad is `kitty --class kitty --name spterm`, rule floating/terminal and scratch tag, spawn if absent; otherwise XOR its bit on current monitor and focus it when shown. `manage()` centers *all* new windows on full monitor, beyond scratch-specific centering (`dwm.c:1207`). Rules are substring matches applied in order: later matching rules overwrite floating/terminal/noswallow and OR tag bits. Gimp -> tag 9; kitty class marks terminal; title `Event Tester` noswallow; kitty instance `floatterm` floating, `bg` tag 8, `spterm` scratch floating. Rule order can override earlier fields.
- Terminal swallowing via XCB RES PID and Linux `/proc` ancestry: nonterminal GUI descendant replaces terminal until child exits; excludes floating child (`swallowfloating=0`), terminals and noswallow, one child per terminal. Native Wayland has no X11 RES: equivalent requires a different PID/ancestry implementation and app identity handling, including XWayland.
- Sticky visibility is `tag overlap || issticky`; sticky state toggled on focused window; `focus()` tries non-sticky before sticky, then falls back to sticky. Existing `focus()` dereferences `selmon->sel` while scanning sticky windows, so there is a possible null dereference if no selected client. Do not copy bugs blindly.
- Stack navigation/rotation and pushstack are integrated (`stackpos`, `focusstack`, `pushstack`): j/k wrap through visible clients; v means absolute index 0 (first visible), not current helper as README suggests. Shift+v pushes focused client to index 0. Zoom promotes window to master. Focus follows pointer (`enternotify`); focus-stack refuses to change if selected fullscreen and lockfullscreen=1. New nonfloating client disables selected fullscreen (`manage`). Fullscreen removes borders, fills whole monitor incl bar, restores old floating/border/geometry afterwards.
- Per-monitor client lists, tagsets, master factor, count, layout and gap values. No per-tag layouts/config; no key bindings for focusmon/tagmon even though functions exist. New clients attach at head. Xinerama monitors supported. Layouts are tile, bottom stack, Fibonacci spiral/dwindle, deck, monocle, centered master, centered floating master, floating. `vanitygaps.c` implements layouts; nrowgrid flag is defined but nrowgrid not present in configured layouts. Tile default mfact .55, nmaster 1, resizehints off. Gaps enabled by default inner horizontal 20, inner vertical 10, outer horizontal 10, outer vertical 30; changes to all four independently clamped >=0, per selected monitor. Enable/disable and smartgaps are global; smartgaps defaults off and disables outer gaps with one tiled client. Gap values and layout geometry are pixels; map meaning from actual layout code, not just names.
- Bar is built-in X11 drawing, top by default; vacant tags hidden unless selected, urgency changes tag text rendering, no occupancy squares. Layout symbol, selected title with floating indicator, root-window-name status on selected monitor only. No tray. Window/title/status wheel adjusts volume, tag wheel shifts view; root middle toggles bar. Title middle zooms (README mouse table omits this). Focused/normal borders 2px `#50fa7b`/`#808c81`; font monospace 11 plus Noto Color Emoji 11px; norm fg/bg `#C7CCD1`/`#111315`, selected `#F4F4F6`/`#2A2D31`, title `#F4F4F6`/`#1C1F24`. Desktop menu has same normal/selected colors.
- `runAutostart()` is empty. Spawn uses posix_spawnp with inherited environment, shell only for SHCMD. No bar protocol or IPC implementation apparent. DWM's X11 keyboard/mouse grabs, X properties, xrandr, root name and X11 clipboard need Wayland-native replacements rather than blind reuse.

## Session and helper dependencies
- `~/.config/X11/xinitrc`: sets XDG_SESSION_TYPE=x11, adds ~/.local/bin to PATH, HDMI-0 2560x1440 @99.97, disables X screensaver/DPMS/blanking, starts xmodmap and kdeconnectd, imports DISPLAY/XAUTHORITY into systemd and D-Bus, updates GPG tty, xwallpaper zoom from `$XDG_CONFIG_HOME/wallpapers/wall`, starts slstatus then exec dwm. These are X11/desktop-specific: migrate output, keyboard map, idle and wallpaper deliberately rather than copying wholesale. Check actual Xmodmap independently.
- `/home/mattia/src/slstatus/config.h` updates every 1000ms; status is only `datetime` format `" %s  "`, format `%d/%m %R`; writes X root status, requiring Wayland bar integration.
- Bound helper executables resolve to `/home/mattia/src/scripts/bin/` symlinks. `bright` uses ddcutil VCP 10 +/-3, clamp 0..100. `wdmenu-sys` centered dmenu shutdown/reboot confirmation via sudo, or process kill; laptop variant uses login1 D-Bus. `wdmenu-notes` opens/creates markdown in `~/documents/notes/` using kitty/micro; `wdmenu-cheatsheets` chooses PDF under `~/.config/cheatsheets` and opens zathura. `dmenu-term` and `dmenu-yazi` call `dmenu-dir` (fd + dmenu from home, includes hidden `.config` and `.local`) then kitty / kitty -e yazi. `otpmenu` uses pass otp and xclip. `passmenu`, bemoji, dmenu_run and mpc are external. Menu scripts rely on patched dmenu options `-c`, `-l`, `-i`; replace or provide compatibility, including XWayland clipboard semantics and password/OTP security.
- `maimpick full` uses maim to X clipboard PNG; `area` maim -s and only claims clipboard after successful capture; `save` validates clipboard PNG, writes collision-safe `~/pictures/screenshots/screenshot-YYYYMMDD-HHMMSS[-N].png`. Replace with Wayland screenshot/selection/clipboard while preserving these three distinct semantics. Desktop audio wpctl sink mute and +/-3%; keyboard volume commands include an initial 0% opposite-direction adjustment before +/-3, while wheel does direct +/-3. Laptop brightness uses `brightnessctl -d intel_backlight set +5%/5%-`; laptop browser brave-origin-nightly --incognito, power menu runit variant. Desktop browser firefox --private-window; special XF86 AudioPrev/AudioStop control `bright up/down`, not music playback.

## Complete configured bindings
The following comes from the source README, checked against `config.h` and both key headers. Corrections: Mod+v and Shift+v select/push first visible client, Mod+backslash switches previous view, and title middle click zooms. `Mod` = Super. All machine-specific, XF86 and mouse bindings are included.

## Tags

| Keybind | Action |
|--------|--------|
| Mod + 1..9 | view tag |
| Mod + Ctrl + 1..9 | toggle view tag |
| Mod + Shift + 1..9 | tag window |
| Mod + Ctrl + Shift + 1..9 | toggle tag on window |
| Mod + 0 | view all tags |
| Mod + Shift + 0 | tag window on all tags |
| Mod + Tab | previous view |
| Mod + Ctrl + Left/Right | shift view |
| Mod + Ctrl + j/k | shift view previous/next |
| Mod + Shift + Left/Right | shift tag |
| Mod + Shift + h/l | shift tag previous/next |

## Focus and windows

| Keybind | Action |
|--------|--------|
| Mod + j/k | focus stack next/prev |
| Mod + Left/Right | focus stack prev/next |
| Mod + v | focus stack current helper |
| Mod + Shift + j/k | move in stack |
| Mod + Shift + v | push stack current helper |
| Mod + q | kill client |
| Mod + Space | zoom to master |
| Mod + Shift + Space | toggle floating |
| Mod + f | toggle fullscreen |
| Mod + s | toggle sticky |

## Layout and sizing

| Keybind | Action |
|--------|--------|
| Mod + t | tile |
| Mod + Shift + t | bstack |
| Mod + y | spiral |
| Mod + Shift + y | dwindle |
| Mod + u | deck |
| Mod + Shift + u | monocle |
| Mod + i | centered master |
| Mod + Shift + i | centered floating master |
| Mod + Shift + f | floating layout |
| Mod + o | increase master count |
| Mod + Shift + o | decrease master count |
| Mod + h/l | decrease/increase master factor |
| Mod + a | toggle gaps |
| Mod + Shift + a | reset default gaps |
| Mod + z/x | increase/decrease gaps |
| Mod + Shift + ' | toggle smart gaps |
| Mod + \ | clear selection to current view |
| Mod + Shift + \ | toggle bar |

## Launchers and apps

| Keybind | Action |
|--------|--------|
| Mod + Return | kitty |
| Mod + Shift + Return | scratchpad terminal |
| Mod + grave | scratchpad terminal |
| Mod + b | selected machine browser (see table above) |
| Mod + Shift + b | selected machine browser in private mode |
| Mod + Shift + w | kitty -e nmtui |
| Mod + Shift + r | kitty -e htop |
| Mod + e | bemoji |
| Mod + F1 | wdmenu-cheatsheets |
| Mod + n | wdmenu-notes |
| Mod + p | passmenu |
| Mod + Shift + p | otpmenu |
| Mod + c | dmenu-term |
| Mod + Shift + c | dmenu-yazi |
| Mod + / | mpc toggle |
| Mod + , | mpc prev |
| Mod + . | mpc next |
| Mod + Delete | machine-specific system menu (see table above) |
| Ctrl + Space | dmenu_run |

## Media and screenshots

| Keybind | Action |
|--------|--------|
| Print | copy full screenshot to clipboard |
| Shift + Print | copy selected area to clipboard, without shadow |
| Ctrl + Print | save clipboard PNG to `~/pictures/screenshots/` |
| XF86XK_AudioMute | mute toggle via wpctl |
| XF86XK_AudioRaiseVolume | volume up via wpctl |
| XF86XK_AudioLowerVolume | volume down via wpctl |

## Mouse

| Keybind | Action |
|--------|--------|
| Mod + Button1 on client | move window |
| Mod + Button2 on client | reset gaps |
| Mod + Button3 on client | resize window |
| Mod + WheelUp/WheelDown on client | gap +/- 1 |
| WheelUp/WheelDown on title/status bar | volume +/- via wpctl |
| Button1 on tag | view tag |
| Button3 on tag | toggle view tag |
| Mod + Button1 on tag | tag window |
| Mod + Button3 on tag | toggle tag on window |
| WheelUp/WheelDown on tag bar | shift view |
| Button2 on root | toggle bar |

Source cross-reference: `/home/mattia/src/dwm/config.h:87-157`, `config/keys-common.h`, `config/keys-desktop.h`, `config/keys-laptop.h`; `STACKKEYS` macro supplies Mod/Mod+Shift j/k/v.
