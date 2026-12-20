# Session checks

After [installation](install.md), save your work and start `startdwl` from a local TTY. Check each machine separately.

- **Display and input** — Check resolution, refresh rate and scaling with `wlr-randr` if installed. Verify pointer movement and keyboard layout.
- **Bar and tags** — Open windows on two tags. Check Super+1–9, Super+Tab, moving a window with Super+Shift+number, focus changes with Super+j/k and the active title. Scroll over the tag area and check the selected tag.
- **Layouts** — Open three windows, try the [configured shortcuts](../config.h), adjust gaps with Super+z/x and reset them with Super+Shift+a.
- **Scratchpad** — Toggle Super+Shift+Enter across tags. Check that the same terminal reappears. Close its shell and reopen it.
- **Rules and swallowing** — Check Gimp on tag 9. Launch a native GUI child from foot and verify the terminal returns when the child exits. Repeat with an X11 client if available. See [swallowing](../SWALLOW.md).
- **Menus** — Open Ctrl+Space and try cancellation. Check notes and power menu cancellation without selecting a power action.
- **Clipboard and screenshots** — Copy sample text between native and XWayland clients. Test Print and Shift+Print. Cancel an area capture and verify the previous clipboard content survives.
- **Audio and brightness** — Check volume keys, mute and bar scrolling with `wpctl get-volume @DEFAULT_AUDIO_SINK@`. Test the [brightness keys](keyboard-config.md) for the selected machine.
- **Sharing** — If using portals, share a test window or output and verify the receiving end and stop control.
- **Exit** — Quit with Super+Shift+q and check that control returns to the TTY.
