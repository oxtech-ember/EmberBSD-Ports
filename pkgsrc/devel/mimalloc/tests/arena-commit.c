/* $NetBSD$ */

/* Check that an allocation can commit pages in a reserved arena. */

#include <mimalloc.h>
#include <stdlib.h>

int
main(void)
{
	const size_t size = 1024 * 1024;
	mi_arena_id_t arena;
	mi_heap_t *heap;
	unsigned char *buf;
	size_t i;

	if (mi_reserve_os_memory_ex(64 * size, false, false, true, &arena))
		return EXIT_FAILURE;
	heap = mi_heap_new_in_arena(arena);
	if (heap == NULL)
		return EXIT_FAILURE;
	buf = mi_heap_malloc(heap, size);
	if (buf == NULL || !mi_arena_contains(arena, buf))
		return EXIT_FAILURE;
	for (i = 0; i < size; i += 4096)
		((volatile unsigned char *)buf)[i] = 1;
	mi_free(buf);
	mi_heap_destroy(heap);
	return EXIT_SUCCESS;
}
