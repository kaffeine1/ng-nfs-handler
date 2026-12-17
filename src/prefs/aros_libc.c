/*
 * NFSPrefs -- native AROS: C library
 *
 * The SDKs taken from the AROS ISOs have no link libraries for the shared
 * posixc/stdcio/stdc libraries, and the static one (libstdc.static.a) has
 * no malloc. NFSPrefs therefore uses the handler's minilibc
 * (src/libc/minilibc.c: memory pool, strings, printf, errno for libnfs),
 * linked with -static; here what minilibc does not have.
 *
 * License: LGPL-2.1
 * Copyright (C) 2026 VagaPPC (Benedetto Lorello)
 */
#include <stdarg.h>
#include <stddef.h>
#include <dos/dos.h>
#include <proto/dos.h>

int vsnprintf(char *dst, size_t size, const char *f, va_list ap);

/* used by dlog() in core.c: lines are at most 512 bytes */
int vsprintf(char *dst, const char *f, va_list ap)
{
    return vsnprintf(dst, 512, f, ap);
}

/* clock of minilibc's time(), which libnfs uses for its timeouts. The
 * handler's one (EClock, src/platform) needs the timer.device it opens;
 * for listing the exports the DOS clock is enough. */
ULONG plat_mono_secs(void)
{
    struct DateStamp ds;
    DateStamp(&ds);
    return ds.ds_Days * 86400 + ds.ds_Minute * 60 + ds.ds_Tick / TICKS_PER_SECOND;
}
