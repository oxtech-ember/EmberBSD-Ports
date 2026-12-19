/*
 * Host test of the pointer motion frame rules in
 * patches/patch-wscons-zz-motion-frames; run tests/motion-frames.sh.
 */
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

enum {
	WSCONS_EVENT_MOUSE_UP = 4,
	WSCONS_EVENT_MOUSE_DELTA_X = 6,
	WSCONS_EVENT_MOUSE_DELTA_Y = 7,
};

#include "motion-frame-extract.h"

int
main(void)
{
	/* The other axis of the same report joins the pending one. */
	assert(!wscons_motion_step_ends(WSCONS_EVENT_MOUSE_DELTA_Y,
	    true, false, true));
	assert(!wscons_motion_step_ends(WSCONS_EVENT_MOUSE_DELTA_X,
	    false, true, true));
	/* Nothing is pending: nothing to end. */
	assert(!wscons_motion_step_ends(WSCONS_EVENT_MOUSE_DELTA_X,
	    false, false, false));
	/* The next report starts, on the same axis or the other one. */
	assert(wscons_motion_step_ends(WSCONS_EVENT_MOUSE_DELTA_X,
	    true, false, false));
	assert(wscons_motion_step_ends(WSCONS_EVENT_MOUSE_DELTA_X,
	    true, true, true));
	assert(wscons_motion_step_ends(WSCONS_EVENT_MOUSE_DELTA_Y,
	    true, false, false));
	/* A button follows the motion that came before it. */
	assert(wscons_motion_step_ends(WSCONS_EVENT_MOUSE_UP,
	    true, true, true));

	assert(wscons_is_mouse_unit("/dev/wsmouse0"));
	assert(wscons_is_mouse_unit("/dev/wsmouse12"));
	assert(!wscons_is_mouse_unit("/dev/wsmouse"));
	assert(!wscons_is_mouse_unit("/dev/wsmouse0x"));
	assert(!wscons_is_mouse_unit("/dev/wskbd0"));

	printf("wscons motion frames: ok\n");
	return 0;
}
