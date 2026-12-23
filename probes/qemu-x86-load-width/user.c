/* The cases on the real CPU: cc -O1 -mavx2 -mfma -o edge-user user.c */
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <ucontext.h>
#include <unistd.h>

uintptr_t resume;
static volatile int faulted;
static char *edge;
static int failed;

static void
report(const char *name, int ok)
{
	printf("%s: %s\n", ok ? "PASS" : "FAIL", name);
	failed += !ok;
}

#include "cases.h"

static void
segv(int sig, siginfo_t *si, void *u)
{
	ucontext_t *uc = u;

	faulted = 1;
	_UC_MACHINE_SET_PC(uc, resume);
}

int
main(void)
{
	long page = sysconf(_SC_PAGESIZE);
	char *p = mmap(NULL, 2 * page, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE, -1, 0);
	struct sigaction sa;

	memset(&sa, 0, sizeof(sa));
	sa.sa_sigaction = segv;
	sa.sa_flags = SA_SIGINFO;
	sigaction(SIGSEGV, &sa, NULL);
	munmap(p + page, page);
	edge = p + page;
	run_cases();
	printf("failed %d\n", failed);
	return failed != 0;
}
