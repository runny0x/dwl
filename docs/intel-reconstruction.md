# Reconstruct and start on the Intel desktop

**Assumption:** the new i5-12600K/UHD 770 machine will run a freshly installed **Arch Linux x86_64 with systemd**, a normal user with sudo access, network and working console login. The distribution was not specified. This is not an Artix recipe; see the non-systemd section. No graphical session currently launches: do not rely on an existing desktop or X11 fallback. These instructions have not been tested on the new GPU or fresh installation. Keep a second VT available throughout.

## Before reformat: preserve the actual source

`origin` is upstream dwl, **not** a backup of this customization. Do not push. After all desired changes have been integrated and committed on the source machine, run in a POSIX shell in the **final integration checkout** (not an old worktree):

```sh
cd /home/mattia/src/dwl-migration
 git status --short --branch
 git log -1 --oneline
 git remote -v
```

Stop if anything needed is uncommitted: review and commit it deliberately, or back it up separately. A bundle only contains committed Git objects; it does not contain ignored `config.h`, untracked files, other home configuration, secrets, or the Git working tree. Inspect and separately back up any needed files, including your fish configuration, wallpapers, password store and GPG keys, with appropriate encryption and permissions. Keep fish configuration and private data in a separate **encrypted, off-machine backup** and review it before any selective restore. Fish includes `conf.d/secrets.fish`, `fish_variables` and X11 autologin `conf.d/login.fish`: do not put those files into this repository or bundle, print their contents, or blindly restore autostart on the fresh system. Do not blindly transfer secrets to an untrusted device. The home-directory and GTK pinentry fixes are included in the repository; this bundle is still not a complete home backup.

The repository itself and its history may contain sensitive or identifying material: the old dwm audit can contain identifying local paths. Review the tracked content and history before sharing or publishing the bundle; keep it private and encrypted. A Git bundle contains history, not just the current snapshot.

Use a mounted backup drive outside the disk being reformatted. Replace the example path with the actual mount; verify that it is mounted and has space. The following preserves the currently checked-out committed history on a named branch, regardless of what other local branches contain:

```sh
BACKUP=/path/to/mounted/backup
 test -d "$BACKUP" || exit 1
 git branch -f reconstruction-export HEAD
 git bundle create "$BACKUP/dwl-custom.bundle" reconstruction-export
 git bundle verify "$BACKUP/dwl-custom.bundle"
 git rev-parse HEAD | tee "$BACKUP/dwl-custom.commit"
 sha256sum "$BACKUP/dwl-custom.bundle" > "$BACKUP/dwl-custom.bundle.sha256"
```

Copy both bundle and checksum to an independent safe location too. Verify the backup drive is readable, and record the commit ID separately. The `reconstruction-export` local branch is a backup marker; no network operation occurs. Repeat the export **after** any further integration/commits, or the bundle will be stale. Review the bundle and home backup before wiping the source disk.

## New Arch installation: restore and build

Use the official Arch installation procedure to install and boot the base OS first; the commands below are not an OS installer. At the console, log in as the normal user. Commands use POSIX shell syntax; if your login shell is fish, enter `sh` first. Replace the mount path below. Verify the checksum against the separately saved commit and a trusted backup, not merely an untrusted copy of the checksum file.

```sh
BACKUP=/path/to/mounted/backup
 cd "$BACKUP"
 sha256sum -c dwl-custom.bundle.sha256
 mkdir -p "$HOME/src"
 git clone -b reconstruction-export "$BACKUP/dwl-custom.bundle" "$HOME/src/dwl-custom"
 cd "$HOME/src/dwl-custom"
 git bundle verify "$BACKUP/dwl-custom.bundle"
 git rev-parse HEAD
 cat "$BACKUP/dwl-custom.commit"
```

The last two IDs must match the recorded final commit. A clone from a bundle does not make upstream the source of your customization; keep the bundle as a backup. Install git before cloning if the base OS does not include it: `sudo pacman -Syu --needed git`. The following synchronizes and upgrades the system rather than doing a partial upgrade. Review the transaction and reboot if a kernel/system update requires it.

```sh
sudo pacman -Syu --needed base-devel pkgconf git python \
  wlroots0.20 wayland wayland-protocols libinput libxkbcommon pixman fcft tllist \
  libxcb xcb-util-wm mesa seatd dbus xorg-xwayland \
  foot fish wmenu noto-fonts noto-fonts-emoji pinentry \
  wl-clipboard grim slurp swaybg pipewire wireplumber fd yazi micro cmus \
  firefox pass zathura mpc
```

These package names were checked against the configured Arch package database; the official `wlroots0.20` package provides the `wlroots-0.20` pkg-config interface and depends on libseat from `seatd` ([package details](https://archlinux.org/packages/extra/x86_64/wlroots0.20/)). This is a **0.20 API/ABI series pin**, not a frozen package version: Arch is rolling, so record `pacman -Q` output and preserve package archives/repositories separately if exact versions are required. If `wlroots0.20` disappears, stop and obtain a compatible 0.20 build; do not silently substitute a newer API. XWayland is enabled in the tracked build and installed here for X11 applications. Mesa is the Intel graphics stack; libseat normally uses logind on Arch. Do not install an Xorg video driver for this Wayland recipe.

```sh
cd "$HOME/src/dwl-custom"
 pkg-config --modversion wlroots-0.20 wayland-server xkbcommon libinput pixman-1 fcft tllist wayland-protocols
 pkg-config --cflags --libs wlroots-0.20 fcft xcb xcb-icccm
 pacman -Q wlroots0.20 wayland-protocols mesa seatd
 make
 make test
 python3 install.py --prefix "$HOME/dwl-test" install
```

Stop on errors. `make` generates `config.h` from tracked defaults only if absent; a separately backed-up `config.h` may override them and must be reviewed before restoring it. The installer installs the built binary, private helpers and man page, not a display-manager session or dependencies. It refuses collisions and symlink/untrusted path components; use an unused user-owned prefix and avoid concurrent modifications. It does not configure or start a session. See [installation and rollback](install.md) for its limitations.

## First native start and recovery

Use a fresh console login on a local VT, not SSH or a nested graphical session. On Arch, logind normally creates the user's runtime directory and grants the active seat access. Check it before starting:

```sh
printf 'tty=%s runtime=%s\n' "$(tty)" "${XDG_RUNTIME_DIR:-unset}"
 loginctl session-status
 stat -c '%U %a %n' "$XDG_RUNTIME_DIR"
 test -d "$XDG_RUNTIME_DIR" && test -O "$XDG_RUNTIME_DIR" && test "$(stat -c %a "$XDG_RUNTIME_DIR")" = 700
```

The runtime check must succeed, and the directory must belong to your user and be mode 700. If absent or invalid, fix the login/PAM/session setup; do not point it at `/tmp` or a shared directory. Confirm the session is active and attached to the local seat in `loginctl session-status`. The launcher uses native DRM/libinput and creates a separate D-Bus session; it logs the path under `~/.local/state/dwl-test/`.

```sh
"$HOME/dwl-test/bin/dwl-tty"
```

On the tracked default, Super+Return opens foot, Ctrl+Space opens the run menu, Super+Shift+q exits dwl. `dwl-foot` uses the shipped foot config, which selects fish; see [foot notes](foot.md). If the screen is black or input fails, switch to another VT with Ctrl+Alt+F3/F4, log in, inspect the printed session log (`ls -lt ~/.local/state/dwl-test/` then read the relevant file), and stop only the affected dwl process if necessary. Check logind seat/device access, Mesa and connected display; do not assume there is a working X11 session. Logs can contain private information. No successful hardware launch or screen sharing has yet been established.

For GTK pinentry, ensure the installed GPG agent is configured to launch the distribution's `pinentry-gtk` executable; the compositor's rules identify `pinentry-gtk` and `Pinentry-gtk` but do not select the pinentry backend. Inspect your existing `~/.gnupg/gpg-agent.conf` before editing, never overwrite it blindly, and use the exact path reported by `command -v pinentry-gtk` for a `pinentry-program` entry. Restart the user's GPG agent only when safe, using `gpgconf --kill gpg-agent`; this affects current GPG operations. Other pinentry backends may have different app IDs. Verify with a test prompt, not by exposing a real password.

The repository includes a byte-for-byte copy of the previous wallpaper as an installation fallback; an existing user wallpaper has priority. Its origin and redistribution rights are unknown, so keep the bundle private. Set `DWL_MUSIC_DIR` in the session environment to the actual migrated library path; otherwise the music picker defaults to `$XDG_MUSIC_DIR` or `$HOME/Music`. Optional tools such as `bemoji`, `pass-otp`, the DDC `bright` helper, cheatsheet PDFs and personal notes need separate installation or backup; this package list does not restore them.

For optional screenshot helpers and wallpaper:

```sh
sudo pacman -Syu --needed grim slurp wl-clipboard swaybg
```

## Fish and login policy

Manual TTY launch is the safe default; no graphical autostart is required. The installed wrapper supplies its own helper PATH. To use fish as the account's login shell, after verifying `/usr/bin/fish` is listed in `/etc/shells`, run `chsh -s /usr/bin/fish` and log out and back in. This changes the login shell; it does not configure a graphical login. Existing fish files should be restored selectively from backup after review. Do **not** blindly install `session/templates/login.fish`: it defaults to `startx`, which is unsuitable when no graphical session works, and an opted-in failed `exec` ends the shell. If considering autostart later, first prove manual start and retain a separate recovery VT. [Session notes](../session/README.md) describe the optional templates and their limits.

## Optional screen sharing

On systemd Arch, install the portal and PipeWire session manager only if needed:

```sh
sudo pacman -Syu --needed xdg-desktop-portal xdg-desktop-portal-wlr pipewire wireplumber
```

The wlroots backend provides its own portal routing configuration ([package](https://archlinux.org/packages/extra/x86_64/xdg-desktop-portal-wlr/)); actual activation and routing depend on the session. The dwl hook imports Wayland variables into the D-Bus activation environment, but the private `dbus-run-session` and systemd user activation environment can differ. The installed packages alone do not prove sharing works. Configure the backend and PipeWire for the actual session, check portal logs, and test a real application's chooser, capture and stop; window/audio sharing is not promised. This path remains unverified.

## Artix or other non-systemd systems

Do not run the Arch package or `loginctl` commands unchanged on Artix. Repository availability and init/service names vary; check distribution packages for wlroots 0.20, Mesa, libseat, a seat provider, D-Bus, the remaining build dependencies and XWayland. Use a distribution-supported seatd service or elogind and configure its socket permissions and active seat according to that init system. Arrange a private owned mode-700 `XDG_RUNTIME_DIR` via the login/PAM stack and a D-Bus session; the launcher checks only that the directory exists. A `dbus-run-session` alone does not grant seat access or create a runtime directory. Portals and PipeWire may need non-systemd service activation; no working recipe is claimed. Verify manually on the target.

## Acceptance and removal

Record actual results for GPU/seat, keyboard, terminal, native and XWayland clients, clipboard, monitor/hotplug, audio and clean exit using the [hardware checklist](native-test-checklist.md) and [feature matrix](feature-parity.md). Pinentry and the compositor-launched terminal's home directory are implemented and have isolated tests; screen sharing remains pending. To remove the private install from the same checkout, exit dwl and run `python3 install.py --prefix "$HOME/dwl-test" uninstall`; modified files are preserved, as are directories and logs. Inspect them manually. Do not use `make uninstall` on a shared prefix.
