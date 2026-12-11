# Renderer loss

The observed native core aborted in `wlr_renderer_destroy`, called by
`gpureset` from `wl_signal_emit_mutable` during a scene output commit. This
identifies the immediate assertion, not why the renderer was lost. In wlroots
0.20.2, renderer destruction asserts that both listener lists are empty. Even
if the compositor unlinks its listener, Wayland's mutable signal emission has
temporary list links until emission returns. The non-graphical regression test
reproduces that assertion with a real pixman renderer and no other registered
listeners; it does not establish that the original core had other listeners.

wlroots recommends destroying and recreating a lost renderer. River defers
recovery to an idle callback specifically to avoid these temporary links. That
alone is not sufficient evidence that recovery is safe in this compositor:
its image-capture scene creation passes the current allocator and renderer to
longer-lived wlroots objects, and all renderer-dependent resources, failures,
and outstanding work would need an audited migration. Until that is done,
dwl logs an error and requests normal event-loop termination rather than
replacing or destroying a renderer in its lost callback. It exits unsuccessfully
once normal cleanup returns. Existing clients will lose their session. The
renderer-loss path and cleanup after a real GPU failure are not verified on
hardware; the underlying cause of loss remains unknown.

`make renderer-lost-test` starts no graphical session or backend. It uses the
installed wlroots and Wayland libraries, and expects wlroots assertions enabled
(the Arch wlroots 0.20.2 build has them). The intentional child-process assertion
is expected output. It tests the original mutable-signal assertion, the actual
dwl lost callback, another listener, and repeated loss notification. It does
not simulate GPU failure or prove hardware cleanup or recovery.

References:
- https://raw.githubusercontent.com/external-mirrors/wlroots/0.20.2/include/wlr/render/wlr_renderer.h
- https://raw.githubusercontent.com/external-mirrors/wlroots/0.20.2/render/wlr_renderer.c
- https://github.com/riverwm/river/blob/main/river/Server.zig (handleRendererLost)
