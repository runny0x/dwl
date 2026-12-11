# Optional fish conf.d integration for foot's command-output selection.
if status is-interactive; and test "$TERM_PROGRAM" = foot
    function __dwl_foot_osc133_start --on-event fish_preexec
        printf "\e]133;C\e\\"
    end
    function __dwl_foot_osc133_end --on-event fish_postexec
        printf "\e]133;D\e\\"
    end
end
