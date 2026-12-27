/* SPDX-License-Identifier: MIT */
/* Check the plugin ABI without a display, a Vulkan device or a model. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

int
main(int argc, char **argv)
{
	void *plugin;

	if (argc != 2)
		return EXIT_FAILURE;
	plugin = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
	if (plugin == NULL) {
		fprintf(stderr, "%s\n", dlerror());
		return EXIT_FAILURE;
	}
	if (dlsym(plugin, "CreateEpFactories") == NULL ||
	    dlsym(plugin, "ReleaseEpFactory") == NULL) {
		fprintf(stderr, "%s\n", dlerror());
		return EXIT_FAILURE;
	}
	if (dlclose(plugin) != 0) {
		fprintf(stderr, "%s\n", dlerror());
		return EXIT_FAILURE;
	}
	puts("WebGPU plugin load and EP entry points passed");
	return EXIT_SUCCESS;
}
