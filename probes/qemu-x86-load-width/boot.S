/* Multiboot entry and the #PF stub for kernel.c. */
	.section .multiboot, "a"
	.align 4
	.long 0x1badb002, 0, -(0x1badb002)

	.text
	.code32
	.globl _start
_start:
	cli
	movl $stack_top, %esp
	call cmain
1:	hlt
	jmp 1b

	.globl pf_stub
pf_stub:
	addl $4, %esp
	pushl %eax
	movl $1, faulted
	movl resume, %eax
	movl %eax, 4(%esp)
	popl %eax
	iretl

	.bss
	.align 16
	.space 16384
stack_top:
