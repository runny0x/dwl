# Native DRM test: current desktop

This is an inventory of the current test machine, not a claim that a native DWL session works. The future target is Intel UHD Graphics 770 on an i5-12600K, not AMD. Keep hardware-specific driver options out of shared compositor configuration.

## Observed locally

- Arch Linux, kernel 7.3.8-arch1-1; GTX 1060 3GB, NVIDIA driver/module 580.196.11, with `nvidia`, `nvidia_modeset`, `nvidia_drm` and `nvidia_uvm` loaded.
- `/dev/dri/card1` belongs to root:video, renderD128 to root:render; the user is in video. HDMI-A-1 is connected. X11 currently reports 2560×1440 at 99.97 Hz; this does not prove a Wayland output mode.
- NVIDIA's GBM and X11 EGL platforms reported vendor NVIDIA, EGL 1.5; Wayland EGL could not initialize with no Wayland session. This is not a native KMS test.
- The current `seat0` login is on VT1; logind is active, seatd is installed but its daemon is inactive. `XDG_RUNTIME_DIR` is private and owned by the user. A new TTY login must establish its own active seat; do not copy the existing graphical session's DISPLAY, WAYLAND_DISPLAY, or D-Bus address into it.
- This user could not read `/sys/module/nvidia_drm/parameters/modeset` or `fbdev` (permission denied), so neither setting is known. Have an administrator read these values; do not infer them from the loaded module or change them without approval. NVIDIA documents KMS as a GBM prerequisite. No driver override is set by this project.
- `tllist`, `xorg-xwayland`, wmenu, grim, slurp, wl-clipboard, swaybg and the wlr portal are not installed on the test host. `kitty`, `foot` and `wpctl` are present. Which tools are needed depends on the workflow; XWayland is required for X11-only clients. Check packages again immediately before testing.
- Versions observed: wlroots 0.20.2, Wayland 1.26.0, wayland-protocols 1.50, libinput 1.32.0, xkbcommon 1.13.3, fcft 3.3.3, pixman 0.46.4, egl-wayland 1.1.24. Test builds also used an extracted, checksum-verified genuine Arch tllist 1.1.0 package; it was not installed system-wide.

## Seat and recovery

Use a separate local VT login, not a terminal emulator inside X11. VT switching suspends the old seat session and transfers the active seat; the sessions do not render simultaneously on the same seat. X11 and DWL both request the same DRM device, and a driver or seat backend may not release/reacquire it cleanly. The exact NVIDIA combination is untested. Do not start a second compositor on the active X11 VT or attempt to steal DRM master.

Before testing, save work and note the original VT (currently VT1, but recheck `loginctl`). From a separate VT, run the repository's dedicated test launcher following the installation guide, with no inherited `DISPLAY`, `WAYLAND_DISPLAY`, or stale graphical-session bus. Return to the original VT using Ctrl+Alt+F1 (or the VT reported by logind). If DWL remains running or keyboard focus is lost, switch to another text VT and terminate only the recorded DWL PID belonging to the test login; do not run `pkill dwl`, stop logind, unload graphics modules, or reboot as an initial recovery step. Preserve the log. If VT switching fails, remote SSH access, if already available, can recover the test process; avoid enabling network services solely for this test without approval.

If the old graphical session cannot safely reacquire the seat, stop testing and report the log. The safer alternative is a planned maintenance window with work saved and X11 cleanly exited by the user before starting DWL; do not automate that transition. A black screen or failed modeset is not evidence that Intel/Mesa will behave the same way.

## Diagnostics, read-only unless marked

```sh
nvidia-smi --query-gpu=name,driver_version --format=csv
lsmod | grep -E '^(nvidia|nvidia_drm|nvidia_modeset|i915)'
ls -l /dev/dri
loginctl list-sessions
loginctl show-session "$XDG_SESSION_ID" -p Active -p Seat -p VTNr -p Type
stat -c '%n %a %U' "$XDG_RUNTIME_DIR"
eglinfo -B
# Administrator only: reads the existing values, makes no configuration changes
sudo cat /sys/module/nvidia_drm/parameters/modeset /sys/module/nvidia_drm/parameters/fbdev
```

A required KMS setting reported as disabled needs a separately approved system change and reboot plan; do not reload modules while the active desktop uses them. Do not assume the previous nested X11 failure predicts native DRM behavior. Do not globally set `WLR_RENDERER`, `WLR_DRM_DEVICES`, `GBM_BACKEND`, `LIBSEAT_BACKEND` or `__GLX_VENDOR_LIBRARY_NAME` unless a specific captured failure warrants a temporary, documented test. For a future Intel/Mesa system, verify i915/DRM and Mesa on that machine independently and start without NVIDIA overrides.

References: [NVIDIA GBM requirements](https://us.download.nvidia.com/XFree86/Linux-x86_64/580.95.05/README/gbm.html), [Arch NVIDIA KMS notes](https://wiki.archlinux.org/title/NVIDIA#DRM_kernel_mode_setting), [DWL upstream](https://codeberg.org/dwl/dwl).
