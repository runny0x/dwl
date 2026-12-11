#define main dwl_main
#include "../dwl.c"
#undef main

void __attribute__((no_instrument_function))
__cyg_profile_func_enter(void *fn, void *caller)
{
	(void)fn; (void)caller;
}

void __attribute__((no_instrument_function))
__cyg_profile_func_exit(void *fn, void *caller)
{
	Client *c;
	static int toggled, busy;
	(void)caller;
	if (fn == (void *)createmon && getenv("DWL_TEST_SCALE") && !busy) {
		struct wlr_output_state state;
		Monitor *m;
		busy = 1;
		wl_list_for_each(m, &mons, link) {
			wlr_output_state_init(&state);
			wlr_output_state_set_scale(&state, 2.0f);
			wlr_output_commit_state(m->wlr_output, &state);
			wlr_output_state_finish(&state);
		}
		updatemons(NULL, NULL);
		busy = 0;
	}
	if (fn != (void *)resize && fn != (void *)commitnotify)
		return;
	wl_list_for_each(c, &clients, link) {
		if (c->isscratch && c->mon && c->scene) {
			fprintf(stderr, "%s %d %d %d %d AREA %d %d %d %d BORDER %u\n",
				fn == (void *)resize ? "SCRATCH" : "COMMIT",
				c->geom.x, c->geom.y, c->geom.width, c->geom.height,
				c->mon->w.x, c->mon->w.y, c->mon->w.width, c->mon->w.height, c->bw);
			if (fn == (void *)commitnotify && !client_is_x11(c)) {
				struct wlr_box actual;
				client_get_geometry(c, &actual);
				fprintf(stderr, "SURFACE %d %d\n", actual.width, actual.height);
			}
			if (fn == (void *)commitnotify && !busy && !toggled && c->scratchshown) {
				busy = toggled = 1;
				togglescratch(NULL);
				fprintf(stderr, "HIDDEN %d\n", !c->scratchshown);
				togglescratch(NULL);
				fprintf(stderr, "SHOWN %d %d %d %d %d\n", c->scratchshown,
						c->geom.x, c->geom.y, c->geom.width, c->geom.height);
				busy = 0;
			}
		}
	}
}

int main(int argc, char **argv) { return dwl_main(argc, argv); }
