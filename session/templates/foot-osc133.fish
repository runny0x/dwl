# Optional fish conf.d integration for foot's command-output selection.
if status is-interactive; and test "$DWL_FOOT_OSC133" = 1
    function __dwl_foot_osc133_start --on-event fish_preexec
        printf "\e]133;C\e\\"
    end
    function __dwl_foot_osc133_end --on-event fish_postexec
        printf "\e]133;D\e\\"
    end
end
