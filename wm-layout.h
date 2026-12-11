/* Geometry of the configured dwm vanitygaps tile layout. */
#ifndef WM_LAYOUT_H
#define WM_LAYOUT_H

struct wm_box { int x, y, width, height; };
struct wm_gaps { int oh, ov, ih, iv; };

static int
wm_visible(int sticky, unsigned int tags, unsigned int view)
{
	return sticky || (tags & view) != 0;
}

static int
wm_client_visible(int scratch, int shown, int sticky, unsigned int tags, unsigned int view)
{
	return scratch ? shown : wm_visible(sticky, tags, view);
}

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

/* bstack is tile transposed: master row on top, stack row below. */
static struct wm_box
wm_bstack(struct wm_box a, struct wm_gaps g, int n, int nmaster, float mfact, int i)
{
	struct wm_box t = wm_tile((struct wm_box){a.y, a.x, a.height, a.width},
			(struct wm_gaps){g.ov, g.oh, g.iv, g.ih}, n, nmaster, mfact, i);
	return (struct wm_box){t.y, t.x, t.height, t.width};
}

static struct wm_box
wm_deck(struct wm_box a, struct wm_gaps g, int n, int nmaster, float mfact, int i)
{
	struct wm_box b = wm_tile(a, g, n, nmaster, mfact, i);
	if (i >= nmaster) {
		b.y = a.y + g.oh;
		b.height = a.height - 2 * g.oh;
	}
	return b;
}

/* Master in the middle; alternating stack clients go right, then left. */
static struct wm_box
wm_centered(struct wm_box a, struct wm_gaps g, int n, int nmaster, float mfact, int i)
{
	int masters = nmaster < n ? nmaster : n;
	int stacks = n - masters, x = a.x + g.ov, w = a.width - 2 * g.ov;
	int mw = w, side = 0, count, index, available, base, extra;
	if (!masters) masters = n, stacks = 0;
	if (stacks) {
		if (stacks > 1) {
			mw = (int)((w - 2 * g.iv) * mfact);
			side = (w - mw - 2 * g.iv) / 2;
		} else {
			mw = (int)((w - g.iv) * mfact);
			side = w - mw - g.iv;
		}
	}
	if (i < masters) {
		count = masters; index = i;
		if (stacks > 1) x += side + g.iv;
		w = mw;
	} else {
		index = (i - masters) / 2;
		count = (stacks + ((i - masters) % 2 ? 0 : 1)) / 2;
		if ((i - masters) % 2 == 0) x += (stacks > 1 ? side + g.iv : 0) + mw + g.iv;
		w = side;
	}
	available = a.height - 2 * g.oh - g.ih * (count - 1);
	base = available / count; extra = available % count;
	return (struct wm_box){x, a.y + g.oh + index * (base + g.ih) + (index < extra ? index : extra),
		w, base + (index < extra)};
}

/* Floating master row over a full-width stack row. */
static struct wm_box
wm_centeredfloating(struct wm_box a, struct wm_gaps g, int n, int nmaster, float mfact, int i)
{
	int masters = n < nmaster ? n : nmaster, stacks = n - masters;
	int mx = a.x + g.ov, my = a.y + g.oh, mh = a.height - 2 * g.oh;
	int mw = a.width - 2 * g.ov - g.iv * (n - 1);
	int sw = a.width - 2 * g.ov - g.iv * (stacks - 1);
	int count, index, available, gap, base, extra;
	if (masters && stacks) {
		mw = a.width > a.height ? (int)(a.width * mfact - g.iv * .8f * (masters - 1))
			: (int)(a.width * .9f - g.iv * .8f * (masters - 1));
		mh = a.width > a.height ? (int)(a.height * .9f - 2 * g.oh) : (int)(a.height * mfact);
		mx = a.x + (a.width - mw) / 2;
		my = a.y + (a.height - mh) / 2;
	}
	if (i < masters) {
		count = masters; index = i; available = mw;
		gap = masters && stacks ? (int)(g.iv * .8f) : g.iv;
	} else {
		count = stacks; index = i - masters; available = sw;
		mx = a.x + g.ov; my = a.y + g.oh; mh = a.height - 2 * g.oh; gap = g.iv;
	}
	base = available / count; extra = available % count;
	return (struct wm_box){mx + index * (base + gap) + (index < extra ? index : extra),
		my, base + (index < extra), mh};
}

/* Adapted from the configured dwm vanitygaps Fibonacci layout. */
static struct wm_box
wm_fibonacci(struct wm_box a, struct wm_gaps g, int n, float mfact,
		int target, int dwindle, int border)
{
	int i = 0, j, nx = a.x + g.ov, ny = g.oh;
	int nw = a.width - 2 * g.ov, nh = a.height - 2 * g.oh;
	for (j = 0; j <= target; j++) {
		if ((i % 2 && nh / 2 > 2 * border) || (!(i % 2) && nw / 2 > 2 * border)) {
			if (i < n - 1) {
				if (i % 2) nh = (nh - g.ih) / 2;
				else nw = (nw - g.iv) / 2;
				if (i % 4 == 2 && !dwindle) nx += nw + g.iv;
				else if (i % 4 == 3 && !dwindle) ny += nh + g.ih;
			}
			if (i % 4 == 0) ny += (dwindle ? 1 : -1) * (nh + g.ih);
			else if (i % 4 == 1) nx += nw + g.iv;
			else if (i % 4 == 2) ny += nh + g.ih;
			else nx += (dwindle ? 1 : -1) * (nw + g.iv);
			if (i == 0) {
				if (n != 1) nw = (int)((a.width - 2 * g.ov - g.iv) * mfact);
				ny = a.y + g.oh;
			} else if (i == 1) nw = a.width - nw - g.iv - 2 * g.ov;
			i++;
		}
	}
	return (struct wm_box){nx, ny, nw, nh};
}
#endif
