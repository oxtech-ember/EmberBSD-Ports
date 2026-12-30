/* SPDX-License-Identifier: BSD-2-Clause */
/* Check the 1280x800 virtual monitor and a surface round trip. */

#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include <wayland-client.h>

struct probe_state {
	struct wl_compositor *compositor;
	struct wl_output *output;
	int32_t width;
	int32_t height;
	int current_mode;
};

static void
registry_global(void *data, struct wl_registry *registry, uint32_t name,
		const char *interface, uint32_t version)
{
	struct probe_state *state = data;

	if (strcmp(interface, wl_compositor_interface.name) == 0 &&
	    state->compositor == NULL)
		state->compositor = wl_registry_bind(registry, name,
		    &wl_compositor_interface, version < 1 ? version : 1);
	else if (strcmp(interface, wl_output_interface.name) == 0 &&
	    state->output == NULL)
		state->output = wl_registry_bind(registry, name,
		    &wl_output_interface, version < 1 ? version : 1);
}

static void
registry_global_remove(void *data, struct wl_registry *registry, uint32_t name)
{
	(void)data;
	(void)registry;
	(void)name;
}

static const struct wl_registry_listener registry_listener = {
	.global = registry_global,
	.global_remove = registry_global_remove,
};

static void
output_geometry(void *data, struct wl_output *output, int32_t x, int32_t y,
		int32_t physical_width, int32_t physical_height, int32_t subpixel,
		const char *make, const char *model, int32_t transform)
{
	(void)data;
	(void)output;
	(void)x;
	(void)y;
	(void)physical_width;
	(void)physical_height;
	(void)subpixel;
	(void)make;
	(void)model;
	(void)transform;
}

static void
output_mode(void *data, struct wl_output *output, uint32_t flags,
	    int32_t width, int32_t height, int32_t refresh)
{
	struct probe_state *state = data;

	(void)output;
	(void)refresh;
	if (flags & WL_OUTPUT_MODE_CURRENT) {
		state->width = width;
		state->height = height;
		state->current_mode = 1;
	}
}

static const struct wl_output_listener output_listener = {
	.geometry = output_geometry,
	.mode = output_mode,
};

int
main(void)
{
	struct probe_state state = {0};
	struct wl_display *display;
	struct wl_registry *registry;
	struct wl_surface *surface;
	int attempt;

	display = wl_display_connect(NULL);
	if (display == NULL) {
		perror("wl_display_connect");
		return 1;
	}
	registry = wl_display_get_registry(display);
	if (registry == NULL ||
	    wl_registry_add_listener(registry, &registry_listener, &state) < 0 ||
	    wl_display_roundtrip(display) < 0) {
		fprintf(stderr, "Wayland registry round-trip failed\n");
		return 1;
	}
	if (state.compositor == NULL || state.output == NULL) {
		fprintf(stderr, "compositor or wl_output global is missing\n");
		return 1;
	}
	if (wl_output_add_listener(state.output, &output_listener, &state) < 0) {
		fprintf(stderr, "wl_output listener setup failed\n");
		return 1;
	}
	surface = wl_compositor_create_surface(state.compositor);
	if (surface == NULL) {
		fprintf(stderr, "wl_compositor_create_surface failed\n");
		return 1;
	}
	wl_surface_commit(surface);
	for (attempt = 0; attempt < 5 && !state.current_mode; attempt++) {
		if (wl_display_roundtrip(display) < 0) {
			fprintf(stderr, "Wayland output round-trip failed\n");
			return 1;
		}
	}
	if (!state.current_mode || state.width != 1280 || state.height != 800) {
		fprintf(stderr, "expected current 1280x800 output, got %dx%d (mode=%d)\n",
		    state.width, state.height, state.current_mode);
		return 1;
	}
	printf("WAYLAND-PASS compositor=connected output=%dx%d surface=committed\n",
	    state.width, state.height);

	wl_surface_destroy(surface);
	wl_output_destroy(state.output);
	wl_compositor_destroy(state.compositor);
	wl_registry_destroy(registry);
	wl_display_disconnect(display);
	return 0;
}
