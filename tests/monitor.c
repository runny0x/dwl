#define main dwl_main
#include "../dwl.c"
#undef main
#include <assert.h>
#include <setjmp.h>

static jmp_buf unexpected_resize;
static int watch_resize;
void __attribute__((no_instrument_function))
__cyg_profile_func_enter(void *fn, void *caller)
{
	(void)caller;
	if (watch_resize && fn == (void *)resize)
		longjmp(unexpected_resize, 1);
}
void __attribute__((no_instrument_function))
__cyg_profile_func_exit(void *fn, void *caller)
{
	(void)fn;
	(void)caller;
}

static void
check_motion_after_last_monitor_removed(void)
{
	Monitor removed = {0};
	Client grabbed = {0};
	struct wlr_seat fake_seat = {0};
	struct wlr_cursor fake_cursor = {0};
	struct wlr_scene *test_scene = wlr_scene_create();
	int i;

	assert(test_scene);
	for (i = 0; i < NUM_LAYERS; i++)
		layers[i] = wlr_scene_tree_create(&test_scene->tree);
	drag_icon = wlr_scene_tree_create(&test_scene->tree);
	assert(drag_icon);
	wl_list_init(&mons);
	wl_list_init(&clients);
	wl_list_init(&fstack);
	seat = &fake_seat;
	cursor = &fake_cursor;
	locked = 1;
	selmon = &removed;
	closemon(&removed);
	assert(selmon == NULL);
	grabc = &grabbed;
	cursor_mode = CurMove;
	motionnotify(0, NULL, 0, 0, 0, 0);
	assert(selmon == NULL && cursor_mode == CurMove);
	wlr_scene_node_destroy(&test_scene->tree.node);
}

int
main(void)
{
	Monitor removed = {0}, other = {0};
	Client remote = {0};
	struct wlr_seat fake_seat = {0};

	wl_list_init(&mons);
	wl_list_init(&clients);
	wl_list_init(&fstack);
	removed.m.width = removed.w.width = 100;
	remote.mon = &other;
	remote.isfloating = 1;
	remote.geom = (struct wlr_box){.x = 250, .y = 30, .width = 50, .height = 50};
	wl_list_insert(&clients, &remote.link);
	selmon = &other;
	seat = &fake_seat;
	locked = 1;
	assert(setjmp(unexpected_resize) == 0 && "unrelated client was resized");
	watch_resize = 1;
	closemon(&removed);
	watch_resize = 0;
	assert(remote.mon == &other && remote.geom.x == 250);
	check_motion_after_last_monitor_removed();
	puts("monitor tests passed");
	return 0;
}
