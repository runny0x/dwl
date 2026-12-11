#include <assert.h>
#include "../wm-layout.h"

int main(void)
{
	struct wm_box area = {0, 0, 1000, 800}, b;
	struct wm_gaps gaps = {10, 30, 20, 10};
	b = wm_tile(area, gaps, 3, 1, 0.55f, 0);
	assert(b.x == 30 && b.y == 10 && b.width == 511 && b.height == 780);
	b = wm_tile(area, gaps, 3, 1, 0.55f, 1);
	assert(b.x == 551 && b.y == 10 && b.width == 418 && b.height == 380);
	b = wm_tile(area, gaps, 3, 1, 0.55f, 2);
	assert(b.x == 551 && b.y == 410 && b.width == 418 && b.height == 380);
	gaps = wm_effective_gaps(gaps, 1, 1, 1);
	assert(gaps.oh == 0 && gaps.ov == 0 && gaps.ih == 20 && gaps.iv == 10);
	gaps = wm_effective_gaps(gaps, 0, 0, 3);
	assert(gaps.oh == 0 && gaps.ov == 0 && gaps.ih == 0 && gaps.iv == 0);
	gaps = wm_adjust_gaps((struct wm_gaps){10, 30, 20, 10}, -15);
	assert(gaps.oh == 0 && gaps.ov == 15 && gaps.ih == 5 && gaps.iv == 0);
	/* vanitygaps bottom stack: master above two side-by-side clients */
	b = wm_bstack(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 1);
	assert(b.x == 30 && b.y == 448 && b.width == 465 && b.height == 342);
	b = wm_deck(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 1);
	assert(b.x == 551 && b.y == 10 && b.width == 418 && b.height == 780);
	b = wm_deck(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 2);
	assert(b.x == 551 && b.y == 10 && b.width == 418 && b.height == 780);
	assert(wm_visible(0, 1, 2) == 0);
	assert(wm_visible(1, 1, 2) == 1);
	assert(wm_visible(0, 1, 1) == 1);
	b = wm_fibonacci(area, (struct wm_gaps){10,30,20,10}, 2, .55f, 0, 0, 2);
	assert(b.x == 30 && b.y == 10 && b.width == 511 && b.height == 780);
	b = wm_fibonacci(area, (struct wm_gaps){10,30,20,10}, 2, .55f, 1, 0, 2);
	assert(b.x == 551 && b.y == 10 && b.width == 419 && b.height == 780);
	b = wm_centered(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 0);
	assert(b.x == 247 && b.y == 10 && b.width == 506 && b.height == 780);
	b = wm_centered(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 1);
	assert(b.x == 763 && b.y == 10 && b.width == 207 && b.height == 780);
	b = wm_centered(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 2);
	assert(b.x == 30 && b.y == 10 && b.width == 207 && b.height == 780);
	b = wm_centeredfloating(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 0);
	assert(b.x == 225 && b.y == 50 && b.width == 550 && b.height == 700);
	b = wm_centeredfloating(area, (struct wm_gaps){10,30,20,10}, 3, 1, .55f, 1);
	assert(b.x == 30 && b.y == 10 && b.width == 465 && b.height == 780);
	assert(!wm_client_visible(1, 0, 0, 1, 2));
	assert(wm_client_visible(1, 1, 0, 1, 2));
	assert(!wm_client_visible(1, 0, 1, 1, 1));
	return 0;
}
