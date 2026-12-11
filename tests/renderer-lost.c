/* No backend or graphical session: exercise dwl's real listener with a
 * wlroots pixman renderer and Wayland's real mutable signal emission. */
#include <wayland-server-core.h>
static int terminate_calls;
static void record_terminate(struct wl_display *display)
{
	terminate_calls++;
	wl_display_terminate(display);
}
#define wl_display_terminate record_terminate
#define main dwl_main
#include "../dwl.c"
#undef main
#undef wl_display_terminate
#include <assert.h>
#include <wlr/render/pixman.h>
#include <sys/resource.h>

static struct wlr_renderer *probe_renderer;
static void
unsafe_destroy(struct wl_listener *listener, void *data)
{
	(void)data;
	wl_list_remove(&listener->link);
	wlr_renderer_destroy(probe_renderer);
}

static void
check_mutable_signal_cannot_destroy_renderer(void)
{
	pid_t pid = fork();
	int status;
	assert(pid >= 0);
	if (pid == 0) {
		struct rlimit limit = {0, 0};
		struct wl_listener listener = {.notify = unsafe_destroy};
		setrlimit(RLIMIT_CORE, &limit);
		probe_renderer = wlr_pixman_renderer_create();
		assert(probe_renderer);
		wl_signal_add(&probe_renderer->events.lost, &listener);
		wl_signal_emit_mutable(&probe_renderer->events.lost, NULL);
		_exit(0);
	}
	assert(waitpid(pid, &status, 0) == pid);
	assert(WIFSIGNALED(status) && WTERMSIG(status) == SIGABRT);
}

static int observed;
static void
other_listener(struct wl_listener *listener, void *data)
{
	(void)listener;
	(void)data;
	observed++;
}

int
main(void)
{
	struct wl_listener other = {.notify = other_listener};
	check_mutable_signal_cannot_destroy_renderer();
	dpy = wl_display_create();
	assert(dpy);
	drw = wlr_pixman_renderer_create();
	assert(drw);
	wl_signal_add(&drw->events.lost, &gpu_reset);
	wl_signal_add(&drw->events.lost, &other);
	wl_signal_emit_mutable(&drw->events.lost, NULL);
	assert(observed == 1);
	assert(terminate_calls == 1);
	assert(renderer_lost);
	wl_signal_emit_mutable(&drw->events.lost, NULL);
	assert(observed == 2 && terminate_calls == 1);
	/* The callback must not destroy/replace the renderer or its listeners. */
	assert(wl_signal_get(&drw->events.lost, gpureset) == &gpu_reset);
	assert(wl_signal_get(&drw->events.lost, other_listener) == &other);
	wl_list_remove(&other.link);
	wl_list_remove(&gpu_reset.link);
	wlr_renderer_destroy(drw);
	wl_display_destroy(dpy);
	return 0;
}
