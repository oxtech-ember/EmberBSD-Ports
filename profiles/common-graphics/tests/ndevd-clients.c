/* Exercise ndevd client handling.  Run as root in a disposable VM. */
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/wait.h>

#include <err.h>
#include <errno.h>
#include <signal.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

struct msg { char event[65], device[65], parent[65]; };

static pid_t daemon_pid;
static int failures;

static int
conn(void)
{
	struct sockaddr_un sun = { .sun_family = AF_UNIX,
	    .sun_path = "/var/run/ndevd.socket" };
	int s = socket(AF_UNIX, SOCK_SEQPACKET | SOCK_CLOEXEC, 0);

	if (s == -1)
		err(1, "socket");
	if (connect(s, (struct sockaddr *)&sun, SUN_LEN(&sun)) == -1) {
		close(s);
		return -1;
	}
	return s;
}

static int
cmd_line(const char *cmd, int count_only, char *out, size_t len)
{
	FILE *f = popen(cmd, "r");
	char buf[256];
	int n = 0;

	if (f == NULL)
		err(1, "popen");
	while (fgets(buf, sizeof(buf), f) != NULL) {
		n++;
		if (!count_only)
			strlcpy(out, buf, len);
	}
	pclose(f);
	return n;
}

static int
ndfds(void)
{
	char cmd[64];

	snprintf(cmd, sizeof(cmd), "/bin/fstat -p %d", (int)daemon_pid);
	return cmd_line(cmd, 1, NULL, 0) - 1;
}

static double
ndcpu(void)
{
	char cmd[64], out[128] = "0:0";
	int m = 0;
	double s = 0;

	snprintf(cmd, sizeof(cmd), "/rescue/ps -o time= -p %d", (int)daemon_pid);
	cmd_line(cmd, 0, out, sizeof(out));
	if (sscanf(out, " %d:%lf", &m, &s) != 2)
		errx(1, "cannot parse CPU time '%s'", out);
	return m * 60 + s;
}

static void
trigger(void)
{
	/* Each cycle attaches and detaches one vnd(4) instance. */
	if (system("/rescue/vndconfig vnd0 /tmp/disk") != 0 ||
	    system("/rescue/vndconfig -u vnd0") != 0)
		errx(1, "vnd cycle failed");
}

/* Read everything that is queued; count the vnd0 detach and attach. */
static int
drain(int fd, int wait_ms)
{
	struct pollfd p = { .fd = fd, .events = POLLIN };
	struct msg m;
	int seen = 0;

	while (poll(&p, 1, wait_ms) == 1) {
		if (recv(fd, &m, sizeof(m), MSG_DONTWAIT) != sizeof(m))
			return -1;
		if (strcmp(m.device, "vnd0") == 0)
			seen++;
	}
	return seen;
}

static void
check(const char *what, int ok)
{
	printf("%s: %s\n", ok ? "PASS" : "FAIL", what);
	if (!ok)
		failures++;
}

static void
events_reach(int *live, int n, const char *what)
{
	int i, got, ok = 1;

	for (i = 0; i < n; i++)
		drain(live[i], 100);
	trigger();
	for (i = 0; i < n; i++) {
		got = drain(live[i], 1500);
		printf("  client %d got %d vnd0 events\n", i, got);
		ok &= got == 2;
	}
	check(what, ok);
}

int
main(int argc, char **argv)
{
	int live[3], unread[5], i, j, s, refused = 0, base, idle, after, fresh;
	int reconnects = 0, held;
	double cpu0, cpu1;
	time_t end;
	pid_t pid;

	if (argc != 2)
		errx(2, "usage: ndevd-clients ndevd-pid");
	setvbuf(stdout, NULL, _IOLBF, 0);
	daemon_pid = atoi(argv[1]);

	base = ndfds();
	for (i = 0; i < 3; i++)
		if ((live[i] = conn()) == -1)
			err(1, "connect live");
	sleep(1);
	idle = ndfds();
	printf("fds: no clients %d, three live clients %d\n", base, idle);
	events_reach(live, 3, "events before the churn");

	for (i = 0; i < 200; i++) {
		if (i % 50 == 0) {
			/* Close with queued data that was never read. */
			for (j = 0; j < 5; j++)
				unread[j] = conn();
			usleep(50000);
			trigger();
			usleep(200000);
			for (j = 0; j < 3; j++)
				drain(live[j], 100);
			for (j = 0; j < 5; j++)
				if (unread[j] != -1)
					close(unread[j]);
		}
		if ((s = conn()) == -1)
			refused++;
		else
			close(s);
		usleep(10000);
	}
	sleep(2);
	after = ndfds();
	printf("after 200 connects: fds %d, refused %d\n", after, refused);
	check("descriptors return to the value with three clients",
	    after == idle);

	/* A client that reconnects at once after EOF, as libudev-bsd does. */
	cpu0 = ndcpu();
	s = -1;
	for (end = time(NULL) + 6; time(NULL) < end;) {
		struct pollfd p;

		if (s == -1 && (s = conn()) == -1) {
			usleep(1000);
			continue;
		}
		p.fd = s;
		p.events = POLLIN;
		if (poll(&p, 1, 500) == 1) {
			struct msg m;

			if (recv(s, &m, sizeof(m), 0) <= 0) {
				close(s);
				s = -1;
				reconnects++;
			}
		}
	}
	cpu1 = ndcpu();
	printf("reconnect loop: %d reconnects, ndevd CPU %.2f s in 6 s\n",
	    reconnects, cpu1 - cpu0);
	check("a new client stays connected", reconnects == 0);
	check("ndevd does not spin", cpu1 - cpu0 < 0.5);
	events_reach(&s, 1, "a new client after the churn receives events");
	close(s);
	events_reach(live, 3, "live clients still receive events");

	/* exec drops the descriptor of a CLOEXEC socket. */
	s = conn();
	if ((pid = fork()) == 0) {
		execl("/rescue/sleep", "sleep", "20", (char *)NULL);
		_exit(127);
	}
	sleep(1);
	close(s);
	sleep(1);
	after = ndfds();
	printf("exec'ed child alive, parent closed: fds %d\n", after);
	check("an exec'ed child holds nothing", after == idle);
	kill(pid, SIGKILL);
	waitpid(pid, NULL, 0);

	/* A forked child without exec keeps the connection open. */
	s = conn();
	if ((pid = fork()) == 0) {
		sleep(600);
		_exit(0);
	}
	close(s);
	sleep(1);
	held = ndfds();
	printf("forked child holds the socket: fds %d\n", held);
	fresh = 0;
	for (i = 0; i < 60; i++) {
		trigger();
		for (j = 0; j < 3; j++) {
			int got = drain(live[j], 50);
			if (got > 0)
				fresh += got;
		}
		if (ndfds() == idle)
			break;
	}
	printf("after %d event pairs: fds %d, live clients got %d\n",
	    i + 1, ndfds(), fresh);
	check("a client that never reads is dropped", ndfds() == idle);
	events_reach(live, 3, "ndevd is not blocked by that client");
	kill(pid, SIGKILL);
	waitpid(pid, NULL, 0);

	for (i = 0; i < 3; i++)
		close(live[i]);
	sleep(1);
	after = ndfds();
	cpu0 = ndcpu();
	sleep(5);
	cpu1 = ndcpu();
	printf("all clients closed: fds %d (start %d), CPU %.2f s in 5 s\n",
	    after, base, cpu1 - cpu0);
	check("descriptors and CPU return to the start",
	    after == base && cpu1 - cpu0 < 0.1);
	printf("RESULT: %d failures\n", failures);
	return failures != 0;
}
