# C lifecycle review: partial

This is not a comprehensive memory-safety audit. The review inspected the
swallow selection/linking and unmap paths, scratch visibility and flag copying,
focus changes, monitor creation/removal and bar drawing/buffer ownership. The
unit suite and isolated headless Wayland swallow/restore, parent-exit and
scratch-terminal scenarios passed. The scratch toggle itself, Xwayland,
monitor hotplug/disable, allocation-failure and shutdown races were not
exercised. Other compositor paths, protocols, input handling and headers were
not comprehensively reviewed. Passing these tests does not establish safety.

## Fixed

When fcft cannot rasterize the ellipsis glyph, `drwl_text` dereferenced a null
pointer during rendering. `tests/drwl.c` replaces only that glyph lookup and
exercises normal and narrow rendering. Against the pre-fix header, the test
reproduced a null dereference with ASan/UBSan; with the guard it passes.

When the selected monitor closes, `closemon` now traverses the monitor list
and selects an enabled remaining monitor. A regression test reproduces the
case where a disabled monitor precedes an enabled one.

## Monitor removal follow-up

Floating-client repositioning now checks that the client belongs to the removed output; a no-selected-monitor guard avoids a null dereference during a pointer move. `tests/monitor.c` simulates both cases. Physical monitor hotplug and live seat switching have not been tested.
