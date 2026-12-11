# Native DRM test: current desktop

This is an inventory of the current test machine, not a claim that a native DWL session works. The future target is Intel UHD Graphics 770 on an i5-12600K, not AMD. Keep hardware-specific driver options out of shared compositor configuration.

## Observed locally

- Arch Linux, kernel 7.3.8-arch1-1; GTX 1060 3GB, NVIDIA driver/module 580.196.11, with `nvidia`, `nvidia_modeset`, `nvidia_drm` and `nvidia_uvm` loaded.
- `/dev/dri/card1` belongs to root:video, renderD128 to root:render; the user is in video. HDMI-A-1 is connected. X11 currently reports 2560×1440 at 99.97 Hz; this does not prove a Wayland output mode.
- NVIDIA's GBM and X11 EGL platforms reported vendor NVIDIA, EGL 1.5; Wayland EGL could not initialize with no Wayland session. This is not a native KMS test.
- The current `seat0` login is on VT1; logind is active, seatd is installed but its daemon is inactive. `XDG_RUNTIME_DIR` is private and owned by the user. A new TTY login must establish its own active seat; do not copy the existing graphical session's DISPLAY, WAYLAND_DISPLAY, or D-Bus address into it.
- At the original audit, this user could not read `/sys/module/nvidia_drm/parameters/modeset` or `fbdev`. The user subsequently reported that both settings are enabled and that a native DWL session started successfully on this host. No driver override is set by this project.
- `tllist`, `xorg-xwayland` and the other requested dependencies have since been installed by the user; check optional tools before use. `kitty`, `foot` and `wpctl` were present at the original inspection. XWayland is required for X11-only clients.
- Versions observed: wlroots 0.20.2, Wayland 1.26.0, wayland-protocols 1.50, libinput 1.32.0, xkbcommon 1.13.3, fcft 3.3.3, pixman 0.46.4, egl-wayland 1.1.24. Test builds also used an extracted, checksum-verified genuine Arch tllist 1.1.0 package; it was not installed system-wide.

## Session boundary

Save work before manually starting a native session from an appropriate local seat login. A prior NVIDIA native session was reported; that is not proof of full parity, safe renderer-loss cleanup, or behavior on future Intel hardware. Do not start a graphical session automatically as a test. Keep your existing desktop and avoid changing drivers or kernel configuration as part of this procedure.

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