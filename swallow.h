/* Linux process ancestry for terminal swallowing. */
#ifndef DWL_SWALLOW_H
#define DWL_SWALLOW_H

#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <sys/types.h>

static pid_t
swallow_stat_parent(const char *stat)
{
	const char *end = strrchr(stat, ')');
	long parent;
	char state;
	if (!end || sscanf(end + 1, " %c %ld", &state, &parent) != 2
			|| parent <= 0 || parent > INT_MAX)
		return 0;
	return (pid_t)parent;
}

static pid_t
swallow_parentpid(pid_t pid)
{
	char path[64], stat[4096];
	FILE *file;
	size_t n;
	if (pid <= 0)
		return 0;
	snprintf(path, sizeof(path), "/proc/%ld/stat", (long)pid);
	if (!(file = fopen(path, "r")))
		return 0;
	n = fread(stat, 1, sizeof(stat) - 1, file);
	fclose(file);
	stat[n] = '\0';
	return swallow_stat_parent(stat);
}
#endif
