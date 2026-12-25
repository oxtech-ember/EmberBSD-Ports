/* SPDX-License-Identifier: BSD-2-Clause */
/*
 * A static C program never uses its unwind tables, but they are a part of its
 * loaded image.
 */
SECTIONS
{
	/DISCARD/ : {
		/* GNU ld cannot remove the section that crtbegin.o uses. */
		*(EXCLUDE_FILE(*crtbegin*.o *crtend*.o) .eh_frame)
		*(.gcc_except_table .gcc_except_table.*)
		*(.ident)
	}
}
INSERT AFTER .text;
