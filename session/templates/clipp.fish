# Optional fish function; preserve X11 behavior in X sessions.
function clipp
    if test -n "$WAYLAND_DISPLAY"
        command wl-copy $argv
    else
        command xclip -selection clipboard $argv
    end
end
