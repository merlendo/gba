.extern gba_main
.section .bootstrap, "ax"
.global _bootstrap

_bootstrap:

	// Init the stack at the end of WRAM (On-chip).
	ldr r13, =wram_stack_addr
	ldr r13, [r13]
	
	mov r0, r15 // Program counter
	mov r1, r14 // Link register.
	mov r2, r13 // Stack pointer.
	bl gba_main

wram_stack_addr:
	.long 0x03007F00
