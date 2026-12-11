#include <assert.h>
#include "../tag-shift.h"
int main(void) {
 assert(shift_tags(1, -1, 9) == 256);
 assert(shift_tags(256, 1, 9) == 1);
 assert(shift_tags(3, 1, 9) == 6);
 assert(shift_tags(3, 9, 9) == 3);
 assert(shift_tags(0, -1, 9) == 0);
 return 0;
}
