#include <assert.h>
#include "bar_logic.h"
int main(void) {
 int widths[] = {10, 20, 30, 40};
 assert(bar_tag_visible(1u << 2, 1u << 0, 0));
 assert(!bar_tag_visible(1u << 2, 1u << 0, 1));
 assert(bar_tag_visible(1u << 2, 1u << 0, 2));
 assert(bar_tag_at(0, widths, 4, 4, 1) == 0);
 assert(bar_tag_at(10, widths, 4, 4, 1) == 2);
 assert(bar_tag_at(39, widths, 4, 4, 1) == 2);
 assert(bar_tag_at(40, widths, 4, 4, 1) == -1);
 assert(bar_shift(1, -1, 4) == 8);
 assert(bar_shift(8, 1, 4) == 1);
 assert(bar_shift(5, 1, 4) == 10);
 return 0;
}
