#define main dwl_main
#include "../dwl.c"
#undef main
#include <assert.h>

static void
check_closemon_selects_enabled(void)
{
	Monitor removed = {0}, disabled = {0}, enabled = {0};
	struct wlr_output off = {0}, on = {.enabled = true};
	struct wlr_scene_buffer offbar = {0}, onbar = {0};
	struct fcft_font font = {0};
	Drwl drawing = {.font = &font};
	struct wlr_seat fake_seat = {0};

	wl_list_init(&mons);
	wl_list_init(&clients);
	wl_list_init(&fstack);
	disabled.wlr_output = &off;
	enabled.wlr_output = &on;
	disabled.scene_buffer = &offbar;
	enabled.scene_buffer = &onbar;
	disabled.drw = enabled.drw = &drawing;
	wl_list_insert(mons.prev, &disabled.link);
	wl_list_insert(mons.prev, &enabled.link);
	selmon = &removed;
	seat = &fake_seat;
	locked = 1;
	closemon(&removed);
	assert(selmon == &enabled);
	locked = 0;
}

static void
check_binding(uint32_t mod, xkb_keysym_t sym, void (*func)(const Arg *), int value)
{
	size_t i;
	int found = 0;
	for (i = 0; i < LENGTH(keys); i++)
		if (keys[i].mod == mod && keys[i].keysym == sym) {
			assert(keys[i].func == func && keys[i].arg.i == value);
			found++;
		}
	assert(found == 1);
}

static void
check_order(Client **expected, size_t n)
{
	Client *c;
	size_t i = 0;
	wl_list_for_each(c, &clients, link) {
		assert(i < n && c == expected[i]);
		assert(c->link.next->prev == &c->link);
		assert(c->link.prev->next == &c->link);
		i++;
	}
	assert(i == n);
}

int
main(void)
{
	Monitor mon = {0}, other = {0};
	Client a = {0}, b = {0}, c = {0}, hidden = {0}, term = {0}, remote = {0};
	Client *initial[] = {&a, &hidden, &b, &term, &remote, &c};
	Client *after[] = {&hidden, &b, &a, &term, &remote, &c};
	Client *first[] = {&c, &hidden, &b, &a, &term, &remote};
	Client *last[] = {&hidden, &b, &a, &c, &term, &remote};
	size_t i;
	check_binding(MODKEY, XKB_KEY_v, focusfirst, 0);
	check_binding(MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_j, pushstack, 1);
	check_binding(MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_k, pushstack, -1);
	check_binding(MODKEY|WLR_MODIFIER_SHIFT, XKB_KEY_v, pushstack, 0);
	wl_list_init(&clients);
	wl_list_init(&fstack);
	mon.tagset[0] = other.tagset[0] = 1;
	for (i = 0; i < LENGTH(initial); i++) {
		initial[i]->mon = &mon;
		initial[i]->tags = 1;
		wl_list_insert(clients.prev, &initial[i]->link);
		wl_list_insert(fstack.prev, &initial[i]->flink);
	}
	hidden.tags = 2;
	remote.mon = &other;
	term.swallowedby = &b;
	b.swallowing = &term;
	assert(stackmove(&a, &mon, 1));
	check_order(after, LENGTH(after));
	assert(fstack.next == &a.flink && fstack.prev == &c.flink);
	assert(stackmove(&c, &mon, 1));
	check_order(first, LENGTH(first));
	assert(stackmove(&c, &mon, -1));
	check_order(last, LENGTH(last));
	assert(stackmove(&a, &mon, 0));
	assert(clients.next == &a.link);
	assert(!stackmove(&a, &mon, 0));
	assert(!stackmove(&term, &mon, 1));
	assert(!stackmove(NULL, &mon, 1));
	assert(term.swallowedby == &b && b.swallowing == &term);
	assert(wl_list_length(&clients) == 6 && wl_list_length(&fstack) == 6);
	check_closemon_selects_enabled();
	puts("stack navigation tests passed");
	return 0;
}
