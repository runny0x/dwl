#define main dwl_main
#include "../dwl.c"
#undef main
#include <assert.h>

static int
visible(Client *client, Monitor *monitor)
{
	return VISIBLEON(client, monitor);
}

int main(void)
{
	Monitor mon = {0};
	Client terminal = {0}, ancestor = {0}, child = {0};
	int pipefd[2];
	pid_t pid;
	assert(pipe(pipefd) == 0);
	pid = fork();
	assert(pid >= 0);
	if (pid == 0) {
		char b;
		close(pipefd[1]);
		(void)read(pipefd[0], &b, 1);
		_exit(0);
	}
	close(pipefd[0]);
	wl_list_init(&clients);
	terminal.isterm = 1;
	terminal.pid = getpid();
	terminal.mon = &mon;
	terminal.tags = 1;
	ancestor.isterm = 1;
	ancestor.pid = getppid();
	ancestor.mon = &mon;
	mon.tagset[0] = 1;
	child.pid = pid;
	wl_list_insert(&clients, &terminal.link);
	wl_list_insert(&clients, &ancestor.link);
	assert(termforwin(&child) == &terminal);
	child.noswallow = 1;
	assert(termforwin(&child) == NULL);
	child.noswallow = 0;
	child.isterm = 1;
	assert(termforwin(&child) == NULL);
	child.isterm = 0;
	terminal.swallowedby = &child;
	assert(!visible(&terminal, &mon));
	assert(termforwin(&child) == &ancestor);
	ancestor.swallowedby = &child;
	assert(termforwin(&child) == NULL);
	terminal.isscratch = 1;
	terminal.scratchshown = 0;
	terminal.issticky = 1;
	swallowcopyflags(&child, &terminal);
	assert(child.isscratch && !child.scratchshown && child.issticky);
	child.scratchshown = 1;
	child.issticky = 0;
	swallowcopyflags(&terminal, &child);
	assert(terminal.isscratch && terminal.scratchshown && !terminal.issticky);
	ancestor.mon = NULL;
	terminal.tags = 2;
	child.mon = &mon;
	child.tags = 4;
	wl_list_insert(&clients, &child.link);
	assert(baroccupied(&mon) == 4);
	close(pipefd[1]);
	waitpid(pid, NULL, 0);
	puts("swallow selection tests passed");
	return 0;
}
