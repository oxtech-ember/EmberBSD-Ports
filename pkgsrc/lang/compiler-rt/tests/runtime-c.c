/* SPDX-License-Identifier: BSD-2-Clause
 * Origin: EmberBSD (AI-assisted).
 * Link and target-execution smoke for the selected compiler builtins.
 */
#include <stdio.h>

#ifdef __SIZEOF_INT128__
typedef __int128 runtime_int_t;
#define RUNTIME_DIVIDEND (((runtime_int_t)1 << 100) + 23)
#else
typedef long long runtime_int_t;
#define RUNTIME_DIVIDEND (((runtime_int_t)1 << 50) + 23)
#endif

static volatile runtime_int_t dividend = RUNTIME_DIVIDEND;
static volatile runtime_int_t divisor = 7;

int
main(void)
{
	runtime_int_t quotient = dividend / divisor;
	runtime_int_t remainder = dividend % divisor;

	if (quotient * divisor + remainder != dividend)
		return 1;
	puts("PASS: compiler-rt integer division");
	return 0;
}
