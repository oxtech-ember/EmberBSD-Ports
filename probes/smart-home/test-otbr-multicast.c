/* SPDX-License-Identifier: BSD-2-Clause */
/* Origin: EmberBSD contributors (AI-assisted). */
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/sysctl.h>

#include <arpa/inet.h>
#include <net/if.h>
#include <netinet/in.h>

#include <err.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int
member(const struct ipv6_mreq *req)
{
	int oid[4];
	const size_t stride = 2 * sizeof(struct in6_addr) + sizeof(uint32_t);
	size_t count = 4, len;
	unsigned char *records;
	int found = 0;

	if (sysctlnametomib("net.inet6.multicast", oid, &count) == -1)
		err(1, "sysctlnametomib");
	if (count != 3)
		errx(1, "unexpected IPv6 multicast OID length");
	oid[3] = req->ipv6mr_interface;
	records = asysctl(oid, 4, &len);
	if (records == NULL && len != 0)
		err(1, "multicast");
	if (len % stride != 0)
		errx(1, "partial membership record");
	for (size_t i = 0; i < len; i += stride) {
		if (memcmp(records + i + sizeof(struct in6_addr),
		    &req->ipv6mr_multiaddr, sizeof(struct in6_addr)) == 0)
			found++;
	}
	free(records);
	return found;
}

int
main(void)
{
	struct ipv6_mreq first = {0}, other;
	int fd = socket(AF_INET6, SOCK_DGRAM, IPPROTO_UDP);
	int second = socket(AF_INET6, SOCK_DGRAM, IPPROTO_UDP);

	if (fd == -1 || second == -1)
		err(1, "socket");
	first.ipv6mr_interface = if_nametoindex("lo0");
	if (first.ipv6mr_interface == 0)
		err(1, "lo0");
	other = first;
	if (inet_pton(AF_INET6, "ff05::ed:1", &first.ipv6mr_multiaddr) != 1 ||
	    inet_pton(AF_INET6, "ff05::ed:2", &other.ipv6mr_multiaddr) != 1)
		errx(1, "inet_pton");
	if (member(&first) || member(&other))
		errx(1, "unexpected group before join");
	if (setsockopt(fd, IPPROTO_IPV6, IPV6_JOIN_GROUP, &first,
	    sizeof(first)) == -1 || setsockopt(second, IPPROTO_IPV6,
	    IPV6_JOIN_GROUP, &first, sizeof(first)) == -1)
		err(1, "join");
	if (!member(&first) || member(&other))
		errx(1, "invalid join snapshot");
	if (setsockopt(fd, IPPROTO_IPV6, IPV6_LEAVE_GROUP, &first,
	    sizeof(first)) == -1)
		err(1, "leave");
	if (!member(&first))
		errx(1, "second subscriber lost the group");
	close(second);
	close(fd);
	for (int i = 0; i < 100 && member(&first); ++i)
		usleep(10000);
	if (member(&first) || member(&other))
		errx(1, "stale group after close");
	puts("CHECK-OK-MULTICAST");
	return 0;
}
