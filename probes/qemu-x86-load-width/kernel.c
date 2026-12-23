/*
 * The cases under an emulator, without a guest OS:
 *   qemu-system-x86_64 -cpu max -kernel edge.elf -serial stdio -display none \
 *       -device isa-debug-exit,iobase=0xf4,iosize=4
 */
typedef __UINTPTR_TYPE__ uintptr_t;
typedef __UINT16_TYPE__ u16;
typedef __UINT32_TYPE__ uint32;
typedef __UINT64_TYPE__ u64;

#define PAGE 0x300000u

uintptr_t resume;
volatile int faulted;
static char *const edge = (char *)(PAGE + 4096);
static int failed;

/* The compiler can turn the copy loops into these calls. */
void *
memcpy(void *to, const void *from, __SIZE_TYPE__ n)
{
	for (__SIZE_TYPE__ i = 0; i < n; i++)
		((volatile char *)to)[i] = ((const char *)from)[i];
	return to;
}

void *
memset(void *to, int c, __SIZE_TYPE__ n)
{
	for (__SIZE_TYPE__ i = 0; i < n; i++)
		((volatile char *)to)[i] = c;
	return to;
}

static void
outb(u16 port, unsigned char v)
{
	__asm__ volatile("outb %0, %1" :: "a" (v), "Nd" (port));
}

static void
print(const char *s)
{
	while (*s != '\0')
		outb(0x3f8, *s++);
}

static void
report(const char *name, int ok)
{
	print(ok ? "PASS: " : "FAIL: ");
	print(name);
	print("\n");
	failed += !ok;
}

#include "cases.h"

void pf_stub(void);

static u64 gdt[3] = { 0, 0x00cf9a000000ffffULL, 0x00cf92000000ffffULL };
static u64 idt[32];
static uint32 pd[1024] __attribute__((aligned(4096)));
static uint32 pt[1024] __attribute__((aligned(4096)));

void
cmain(void)
{
	struct __attribute__((packed)) { u16 limit; uint32 base; } r;
	uint32 cr, h = (uint32)pf_stub;

	r.limit = sizeof(gdt) - 1, r.base = (uint32)gdt;
	__asm__ volatile("lgdt %0\n\tljmp $8, $1f\n1:\n\tmovl $16, %%eax\n\t"
	    "movl %%eax, %%ds\n\tmovl %%eax, %%es\n\tmovl %%eax, %%ss" :: "m" (r) : "eax");
	idt[14] = (h & 0xffff) | (8ULL << 16) | (0x8e00ULL << 32) | ((u64)(h >> 16) << 48);
	r.limit = sizeof(idt) - 1, r.base = (uint32)idt;
	__asm__ volatile("lidt %0" :: "m" (r));

	/* Identity map of the first 4 MiB; only PAGE + 0x1000 is absent. */
	for (uint32 i = 0; i < 1024; i++)
		pt[i] = (i << 12) | 3;
	pt[(PAGE + 4096) >> 12] = 0;
	pd[0] = (uint32)pt | 3;
	__asm__ volatile("movl %0, %%cr3" :: "r" (pd));
	__asm__ volatile("movl %%cr0, %0" : "=r" (cr));
	cr = (cr & ~4u) | 0x80000002u;
	__asm__ volatile("movl %0, %%cr0" :: "r" (cr));
	__asm__ volatile("movl %%cr4, %0" : "=r" (cr));
	__asm__ volatile("movl %0, %%cr4" :: "r" (cr | 0x40600));
	__asm__ volatile("xsetbv" :: "c" (0), "a" (7), "d" (0));

	run_cases();
	print(failed ? "failed\n" : "failed 0\n");
	__asm__ volatile("outl %0, %1" :: "a" (0), "Nd" ((u16)0xf4));
}
