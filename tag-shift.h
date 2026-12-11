/* Rotate a tag mask; count is 1..31, as required by TAGCOUNT. */
static unsigned int
shift_tags(unsigned int tags, int direction, unsigned int count)
{
	unsigned int mask = (1u << count) - 1;
	unsigned int steps = (unsigned int)((direction % (int)count + (int)count) % (int)count);
	tags &= mask;
	return steps ? ((tags << steps) | (tags >> (count - steps))) & mask : tags;
}
