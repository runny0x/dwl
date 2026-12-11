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
	(void)caller;
	if (fn != (void *)resize && fn != (void *)commitnotify)
		return;
	wl_list_for_each(c, &clients, link) {
		if (c->isscratch && c->mon && c->scene) {
			fprintf(stderr, "%s %d %d %d %d AREA %d %d %d %d BORDER %u\n",
				fn == (void *)resize ? "SCRATCH" : "COMMIT",
				c->geom.x, c->geom.y, c->geom.width, c->geom.height,
				c->mon->w.x, c->mon->w.y, c->mon->w.width, c->mon->w.height, c->bw);
		}
	}
}

int main(int argc, char **argv) { return dwl_main(argc, argv); }
