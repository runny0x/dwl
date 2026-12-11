/* Geometry of the configured dwm vanitygaps tile layout. */
#ifndef WM_LAYOUT_H
#define WM_LAYOUT_H

struct wm_box { int x, y, width, height; };
struct wm_gaps { int oh, ov, ih, iv; };

static struct wm_gaps
wm_adjust_gaps(struct wm_gaps g, int delta)
{
	g.oh = g.oh + delta > 0 ? g.oh + delta : 0;
	g.ov = g.ov + delta > 0 ? g.ov + delta : 0;
	g.ih = g.ih + delta > 0 ? g.ih + delta : 0;
	g.iv = g.iv + delta > 0 ? g.iv + delta : 0;
	return g;
}

static struct wm_gaps
wm_effective_gaps(struct wm_gaps g, int enabled, int smart, int n)
{
	if (!enabled)
		return (struct wm_gaps){0, 0, 0, 0};
	if (smart && n == 1)
		g.oh = g.ov = 0;
	return g;
}

static struct wm_box
wm_tile(struct wm_box a, struct wm_gaps g, int n, int nmaster, float mfact, int i)
{
	int masters = n < nmaster ? n : nmaster;
	int stacks = n - masters;
	int width = a.width - 2 * g.ov;
	int mw = width, sw = width;
	int count, index, available, base, extra;
	struct wm_box b;

	if (masters && stacks) {
		mw = (int)((width - g.iv) * mfact);
		sw = (int)((width - g.iv) * (1 - mfact));
	}
	count = i < masters ? masters : stacks;
	index = i < masters ? i : i - masters;
	available = a.height - 2 * g.oh - g.ih * (count - 1);
	base = available / count;
	extra = available % count;
	b.x = a.x + g.ov + (i < masters || !masters ? 0 : mw + g.iv);
	b.y = a.y + g.oh + index * (base + g.ih) + (index < extra ? index : extra);
	b.width = i < masters ? mw : sw;
	b.height = base + (index < extra);
	return b;
}
#endif
