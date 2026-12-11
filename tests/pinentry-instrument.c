#define main dwl_main
#include "../dwl.c"
#undef main

void __attribute__((no_instrument_function))
__cyg_profile_func_enter(void *fn, void *caller) { (void)fn; (void)caller; }

void __attribute__((no_instrument_function))
__cyg_profile_func_exit(void *fn, void *caller)
{
	Client *c;
	(void)caller;
	if (fn != (void *)mapnotify && fn != (void *)commitnotify)
		return;
	wl_list_for_each(c, &clients, link) {
		if (!c->mon || !c->scene) continue;
		fprintf(stderr, "CLIENT id=[%s] title=[%s] floating=%d noswallow=%d swallowing=%d swallowed=%d geom=%d,%d,%d,%d area=%d,%d,%d,%d\n",
			client_get_appid(c), client_get_title(c), c->isfloating, c->noswallow,
			!!c->swallowing, !!c->swallowedby, c->geom.x, c->geom.y, c->geom.width, c->geom.height,
			c->mon->w.x, c->mon->w.y, c->mon->w.width, c->mon->w.height);
	}
}
int main(int argc, char **argv) { return dwl_main(argc, argv); }
