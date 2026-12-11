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
	return 0;
}
