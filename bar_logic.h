#ifndef BAR_LOGIC_H
#define BAR_LOGIC_H
static int
bar_tag_visible(unsigned int occupied, unsigned int selected, unsigned int i)
{
	return !!((occupied | selected) & (1u << i));
}
static int
bar_tag_at(double x, const int *widths, unsigned int count,
		unsigned int occupied, unsigned int selected)
{
	unsigned int i;
	int end = 0;
	for (i = 0; i < count; i++) {
		if (!bar_tag_visible(occupied, selected, i))
			continue;
		end += widths[i];
		if (x < end)
			return (int)i;
	}
	return -1;
}
static unsigned int
bar_shift(unsigned int tags, int direction, unsigned int count)
{
	unsigned int mask = (1u << count) - 1;
	tags &= mask;
	return direction > 0 ? ((tags << 1) | (tags >> (count - 1))) & mask
		: ((tags >> 1) | (tags << (count - 1))) & mask;
}
#endif
