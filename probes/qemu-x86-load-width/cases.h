/*
 * Vector loads that end at the last byte of a readable page.  The next page
 * is absent.  A CPU reads only the bytes that the instruction needs, so only
 * the last two cases may fault or must fault.
 *
 * The includer gives: uintptr_t resume; volatile int faulted;
 * char *edge (first absent byte); report(name, ok).
 */
typedef __UINT8_TYPE__ u8;
typedef __UINT32_TYPE__ u32;
typedef __INT32_TYPE__ s32;

#ifdef __x86_64__
#define ARM "leaq 1f(%%rip), %%rax\n\tmovq %%rax, resume(%%rip)\n\t"
#define AX "rax"
#else
#define ARM "movl $1f, resume\n\t"
#define AX "eax"
#endif

static u8 out[32], want[32];
static const u32 masks[5][8] = {
	{ 0 },
	{ -1u },
	{ -1u, -1u },
	{ -1u, -1u, -1u, -1u },
	{ -1u, -1u, -1u, -1u, -1u },
};
static const u8 pattern[32] = {
	0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17,
	0x18, 0x19, 0x1a, 0x1b, 0x1c, 0x1d, 0x1e, 0x1f,
	0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27,
	0x28, 0x29, 0x2a, 0x2b, 0x2c, 0x2d, 0x2e, 0x2f,
};

static void
clear(void)
{
	for (int i = 0; i < 32; i++)
		out[i] = 0xee, want[i] = 0;
	faulted = 0;
}

static int
same(int n)
{
	for (int i = 0; i < n; i++)
		if (out[i] != want[i])
			return 0;
	return 1;
}

static void
copy(const void *from, int n)
{
	for (int i = 0; i < n; i++)
		want[i] = ((const u8 *)from)[i];
}

static void
want_double(const char *p, int n)
{
	for (int i = 0; i < n; i++) {
		s32 v = *(const s32 *)(p + 4 * i);
		double d = v;
		for (int k = 0; k < 8; k++)
			want[8 * i + k] = ((u8 *)&d)[k];
	}
}

#define RUN(insn, store, addr, ...)					\
	__asm__ volatile(ARM insn "\n1:\n\t" store			\
	    :: [p] "r" (addr), [o] "r" (out), ##__VA_ARGS__		\
	    : AX, "memory", "xmm0", "xmm1", "xmm2", "mm0")

#define CHECK(name, n) report(name, !faulted && same(n))

/* A masked load of 32 bytes: lanes is the number of lanes that are on. */
#define MASKED(name, insn, addr, lanes32, bytes)			\
	do {								\
		clear();						\
		copy(addr, bytes);					\
		RUN("vmovdqu (%[m]), %%ymm0\n\t" insn " (%[p]), %%ymm0, %%ymm1", \
		    "vmovdqu %%ymm1, (%[o])", addr, [m] "r" (masks[lanes32])); \
		CHECK(name, 32);					\
	} while (0)

/*
 * One scalar FMA form.  The registers hold 0 and 1, so the result is the
 * memory element or its negation.  The operand is the last one of the page.
 */
#define FMA(insn, sz, mov, dest, src2, neg)				\
	do {								\
		clear();						\
		p = edge - sz;						\
		copy(p, sz);						\
		want[sz - 1] ^= (neg) << 7;				\
		RUN(mov " (%[x]), %%xmm0\n\t" mov " (%[y]), %%xmm1\n\t"	\
		    insn " (%[p]), %%xmm1, %%xmm0",			\
		    "vmovdqu %%xmm0, (%[o])", p,			\
		    [x] "r" (dest), [y] "r" (src2));			\
		CHECK(insn " m" #sz, 16);				\
	} while (0)

/* In the 132 and 231 forms the memory element is a factor. */
#define FMA_ALL(op, n132, n213, sub)					\
	do {								\
		FMA(op "132ss", 4, "vmovss", &f1, &f0, n132);		\
		FMA(op "231ss", 4, "vmovss", &f0, &f1, n132);		\
		FMA(op "213ss", 4, "vmovss", &f0, &f0, sub);		\
		FMA(op "132sd", 8, "vmovsd", &d1, &d0, n132);		\
		FMA(op "231sd", 8, "vmovsd", &d0, &d1, n132);		\
		FMA(op "213sd", 8, "vmovsd", &d0, &d0, sub);		\
	} while (0)

static void
run_cases(void)
{
	static const float f0 = 0, f1 = 1;
	static const double d0 = 0, d1 = 1;
	char *p;

	for (int i = 1; i <= 64; i++)
		edge[-i] = (char)(i * 7 + 3);

	clear();
	p = edge - 8;
	want_double(p, 2);
	RUN("cvtdq2pd (%[p]), %%xmm0", "movdqu %%xmm0, (%[o])", p);
	CHECK("cvtdq2pd m64", 16);

	clear();
	want_double(p, 2);
	RUN("vcvtdq2pd (%[p]), %%xmm0", "vmovdqu %%xmm0, (%[o])", p);
	CHECK("vcvtdq2pd xmm, m64", 16);

	clear();
	p = edge - 16;
	want_double(p, 4);
	RUN("vcvtdq2pd (%[p]), %%ymm0", "vmovdqu %%ymm0, (%[o])", p);
	CHECK("vcvtdq2pd ymm, m128", 32);

	p = edge - 4;
	clear();
	for (int i = 0; i < 4; i++)
		want[2 * i] = pattern[i], want[2 * i + 1] = p[i];
	RUN("movq (%[s]), %%mm0\n\tpunpcklbw (%[p]), %%mm0",
	    "movq %%mm0, (%[o])\n\temms", p, [s] "r" (pattern));
	CHECK("punpcklbw mm, m32", 8);

	clear();
	for (int i = 0; i < 4; i++)
		want[i + 2 * (i / 2)] = pattern[i], want[i + 2 * (i / 2) + 2] = p[i];
	RUN("movq (%[s]), %%mm0\n\tpunpcklwd (%[p]), %%mm0",
	    "movq %%mm0, (%[o])\n\temms", p, [s] "r" (pattern));
	CHECK("punpcklwd mm, m32", 8);

	clear();
	for (int i = 0; i < 4; i++)
		want[i] = pattern[i], want[i + 4] = p[i];
	RUN("movq (%[s]), %%mm0\n\tpunpckldq (%[p]), %%mm0",
	    "movq %%mm0, (%[o])\n\temms", p, [s] "r" (pattern));
	CHECK("punpckldq mm, m32", 8);

	MASKED("vpmaskmovd ymm, four lanes", "vpmaskmovd", edge - 16, 3, 16);
	MASKED("vpmaskmovd ymm, one lane", "vpmaskmovd", edge - 4, 1, 4);
	MASKED("vpmaskmovq ymm, two lanes", "vpmaskmovq", edge - 16, 3, 16);
	MASKED("vmaskmovps ymm, four lanes", "vmaskmovps", edge - 16, 3, 16);
	MASKED("vmaskmovpd ymm, two lanes", "vmaskmovpd", edge - 16, 3, 16);
	MASKED("vpmaskmovd ymm, no lane, absent page", "vpmaskmovd", edge, 0, 0);

	clear();
	p = edge - 4;
	copy(p, 4);
	RUN("vmovdqu (%[m]), %%xmm0\n\tvpmaskmovd (%[p]), %%xmm0, %%xmm1",
	    "vmovdqu %%ymm1, (%[o])", p, [m] "r" (masks[1]));
	CHECK("vpmaskmovd xmm, one lane", 32);

	clear();
	p = edge - 16;
	copy(p, 16);
	RUN("vmovdqu (%[m]), %%ymm0\n\tvpmaskmovd (%[p]), %%ymm0, %%ymm0",
	    "vmovdqu %%ymm0, (%[o])", p, [m] "r" (masks[3]));
	CHECK("vpmaskmovd, mask is destination", 32);

	FMA_ALL("vfmadd", 0, 0, 0);
	FMA_ALL("vfmsub", 0, 0, 1);
	FMA_ALL("vfnmadd", 1, 1, 0);
	FMA_ALL("vfnmsub", 1, 1, 1);

	/* Controls that QEMU already loads with the right size. */
	clear();
	p = edge - 8;
	for (int i = 0; i < 8; i++)
		want[2 * i] = p[i];
	RUN("pmovzxbw (%[p]), %%xmm0", "movdqu %%xmm0, (%[o])", p);
	CHECK("pmovzxbw xmm, m64", 16);

	/* A lane that is on and absent must fault and keep the destination. */
	clear();
	p = edge - 16;
	copy(pattern, 32);
	RUN("vmovdqu (%[s]), %%ymm1\n\tvmovdqu (%[m]), %%ymm0\n\t"
	    "vpmaskmovd (%[p]), %%ymm0, %%ymm1",
	    "vmovdqu %%ymm1, (%[o])", p, [m] "r" (masks[4]), [s] "r" (pattern));
	report("absent lane on: fault, destination kept", faulted && same(32));

	clear();
	RUN("vmovdqu (%[s]), %%ymm0\n\tvpmaskmovd (%[p]), %%ymm0, %%ymm0",
	    "vmovdqu %%ymm0, (%[o])", edge, [s] "r" (masks[4]));
	copy(masks[4], 32);
	report("fault with mask as destination keeps the mask", faulted && same(32));
}
