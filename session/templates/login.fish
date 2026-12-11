# Template: replace (do not add alongside) the existing login.fish only after
# testing manually. Default stays X11. Set DWL_AUTO_START=1 to opt into dwl.
if status is-login; and test "$XDG_VTNR" = 1; and test -z "$DISPLAY"; and test -z "$WAYLAND_DISPLAY"; and test -z "$WAYLAND_SOCKET"; and test "$XDG_SESSION_TYPE" != wayland; and test "$XDG_SESSION_TYPE" != x11
    if test "$DWL_AUTO_START" = 1
        exec dwl-session
    else
        exec startx "$XDG_CONFIG_HOME/X11/xinitrc"
    end
end
