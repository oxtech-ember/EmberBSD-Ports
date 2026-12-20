/* SPDX-License-Identifier: BSD-2-Clause */
/* Origin: EmberBSD (AI-assisted). */
#ifndef EMBERBSD_CATALOG_PATH_H
#define EMBERBSD_CATALOG_PATH_H

#include <limits.h>
#include <mach-o/dyld.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Both installed tools live in PREFIX/bin. Follow executable symlinks. */
static int
emberbsd_catalog_path(char *out, size_t length, const char *format)
{
	char exe[PATH_MAX], path[PATH_MAX], *slash;
	uint32_t size = sizeof(exe);
	int n;

	if (_NSGetExecutablePath(exe, &size) != 0 || realpath(exe, path) == NULL)
		return -1;
	slash = strrchr(path, '/');
	if (slash == NULL)
		return -1;
	*slash = '\0';
	slash = strrchr(path, '/');
	if (slash == NULL)
		return -1;
	*slash = '\0';
	n = snprintf(out, length, "%s/etc/%s/catalog", path, format);
	return n < 0 || (size_t)n >= length ? -1 : 0;
}
#endif
