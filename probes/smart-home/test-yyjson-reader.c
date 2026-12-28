/* SPDX-License-Identifier: BSD-2-Clause */
/* Origin: EmberBSD contributors (AI-assisted). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <yyjson.h>

static int
read_nested(size_t depth)
{
	char buf[2055];
	yyjson_doc *doc;
	yyjson_read_err error;
	int ok;

	memset(buf, '[', depth);
	buf[depth] = '0';
	memset(buf + depth + 1, ']', depth);
	doc = yyjson_read_opts(buf, 2 * depth + 1, 0, NULL, &error);
	ok = doc != NULL;
	yyjson_doc_free(doc);
	return ok;
}

int
main(void)
{
	char sample[] = "{\"n\":42}";
	uint64_t arena[512];
	yyjson_alc alloc;
	yyjson_read_err error;
	yyjson_doc *doc;

	if (!yyjson_alc_pool_init(&alloc, arena, sizeof(arena)))
		return EXIT_FAILURE;
	doc = yyjson_read_opts(sample, strlen(sample), 0, &alloc, &error);
	if (!doc || yyjson_get_int(yyjson_obj_get(doc->root, "n")) != 42)
		return EXIT_FAILURE;
	yyjson_doc_free(doc);
	if (!read_nested(1000) || read_nested(1025))
		return EXIT_FAILURE;
	puts("CHECK-OK-YYJSON");
	return EXIT_SUCCESS;
}
