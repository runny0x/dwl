/* Rotate a tag mask; count is 1..31. */
static unsigned int
shift_tags(unsigned int tagmask, int direction, unsigned int count)
{
	unsigned int mask = (1u << count) - 1;
	unsigned int steps = (unsigned int)((direction % (int)count + (int)count) % (int)count);
	tagmask &= mask;
	return steps ? ((tagmask << steps) | (tagmask >> (count - steps))) & mask : tagmask;
}
