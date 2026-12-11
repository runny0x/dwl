# Optional fish function; preserve X11 behavior in X sessions.
function clipp
    if test -n "$WAYLAND_DISPLAY"; or test -n "$WAYLAND_SOCKET"
        command wl-copy $argv
    else
        command xclip -selection clipboard $argv
    end
end
