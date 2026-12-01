/*
 * libcall_x86_64.h -- library calls of AROS x86_64 (ABIv11) that keep r12
 *
 * On x86_64 the library base goes in r12: the AROS_LIBCALL_INIT/EXIT macros
 * of the SDK load it with an asm volatile before the call and restore r12
 * with another one after. With the crosstools gcc r12 did not always hold
 * the base at the call, and the library ran with a wrong one. Found in
 * NFSPrefs (gethostbyaddr() crashed in AROSTCP, MUI_NewObjectA() in
 * muimaster) and in the handler (gethostbyname() in amiga_getaddrinfo(),
 * ReadArgs() in read_args()).
 *
 * Two causes, both handled for the x86_64 build (see the Makefile):
 *   - gcc uses r12 as an ordinary callee-saved register: after the first
 *     asm it kept its own values there until the call (e.g. __sto).
 *     -ffixed-r12 keeps r12 out of register allocation.
 *   - nothing ties the call to the asm pair: here the same macros, with the
 *     function pointer passed through the first asm and the result through
 *     the second, and a "memory" clobber.
 * Included before everything else in every file (-include).
 *
 * NG-nfs-handler -- LGPL-2.1
 * Copyright (C) 2026 VagaPPC (Benedetto Lorello)
 */
#ifndef NG_LIBCALL_X86_64_H
#define NG_LIBCALL_X86_64_H

#include <exec/types.h>
#include <aros/libcall.h>

#if defined(__x86_64__) && defined(AROS_LIBCALL_INIT)
#undef AROS_LIBCALL_INIT
#undef AROS_LIBCALL_EXIT
#undef AROS_LIBCALLNR_EXIT

#define AROS_LIBCALL_INIT(bn, o) \
    APTR __sto; \
    APTR _bn = (APTR)bn; \
    APTR __func = __AROS_GETVECADDR(_bn, o); \
    __asm__ __volatile__("movq %%r12, %0\n    movq %2, %%r12" \
                         : "=&rm"(__sto), "+r"(__func) : "rm"(_bn) : "r12", "memory");

#define AROS_LIBCALL_EXIT \
    __asm__ __volatile__("movq %1, %%r12" : "+rm"(__ret) : "rm"(__sto) : "r12", "memory"); \
    __ret;

#define AROS_LIBCALLNR_EXIT \
    __asm__ __volatile__("movq %0, %%r12" : : "rm"(__sto) : "r12", "memory");
#endif

#endif
