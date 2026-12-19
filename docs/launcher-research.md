# Native launcher research

The audited X11 dmenu is patched for centering and fuzzy selection. `wmenu` is already used by the port, but does not implement those patches. [Fuzzel](https://codeberg.org/dnkl/fuzzel) is a native Wayland layer-shell launcher and picker. Its [manual](https://manpages.debian.org/trixie/fuzzel/fuzzel.1.en.html) documents stdin/stdout `--dmenu`, `--anchor=center`, `--match-mode=fzf`, `-l`, `-p`, and `/dev/null` to disable caching. `-i` is accepted but ignored. The [upstream changelog](https://codeberg.org/dnkl/fuzzel/raw/branch/master/CHANGELOG.md) says `--cache` and `--match-mode` arrived in 1.11.0; use at least that version and verify the actual installed manual.

`DWL_MENU_BACKEND=fuzzel` affects only `my-menu-run`. It uses `dmenu_path` and executes the selected or typed line through `/bin/sh -c`. Fuzzel accepts unmatched input. Other menus remain on wmenu. The default launcher delegates to `wmenu-run`.

The wrapper tests use command doubles. Check matching, focus and cancellation in a native session.
