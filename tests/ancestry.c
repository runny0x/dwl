#include <assert.h>
#include <stdio.h>
#include <sys/types.h>
#include <unistd.h>
#include "../swallow.h"

int main(void)
{
	char line[] = "123 (name with ) spaces) S 456 1 1";
	assert(swallow_stat_parent(line) == 456);
	assert(swallow_stat_parent("123 (broken) S nope") == 0);
	assert(swallow_parentpid(getpid()) == getppid());
	assert(swallow_parentpid(0) == 0);
	assert(swallow_parentpid(-1) == 0);
	puts("ancestry tests passed");
	return 0;
}
