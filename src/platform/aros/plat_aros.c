/*
 * plat_aros.c -- piattaforma AROS nativa (i386, x86_64, aarch64)
 *
 * AROS ha la stessa API di AmigaOS 3.x per exec, dos, timer, input e
 * bsdsocket (AROSTCP): si riusa plat_os3.c. Cambia solo l'avvio: RunHandler
 * di dos.library crea il processo con NP_Entry = inizio del primo segmento,
 * cioe' la sezione .aros.startup (il linker script di collect-aros la mette
 * in testa al .text). SysBase arriva come argomento: su AROS non c'e' nulla
 * all'indirizzo 4.
 *
 * NG-nfs-handler -- LGPL-2.1
 * Copyright (C) 2026 VagaPPC (Benedetto Lorello)
 */
#include <exec/types.h>
#include <exec/execbase.h>
#include <dos/dosextens.h>
#include <aros/asmcall.h>

struct HandlerStartup;
void handler_main(const struct HandlerStartup *hs);

extern struct ExecBase   *SysBase;
extern struct DosLibrary *DOSBase;

static int plat_aros_entry(struct ExecBase *sysbase);

/* Punto d'ingresso del processo: argomenti come per CreateNewProc() */
__attribute__((section(".aros.startup"), used))
static AROS_UFH3(LONG, plat_aros_start,
                 AROS_UFHA(char *, argstr, A0),
                 AROS_UFHA(ULONG, argsize, D0),
                 AROS_UFHA(struct ExecBase *, sysbase, A6))
{
    AROS_USERFUNC_INIT
    (void)argstr; (void)argsize;
    return plat_aros_entry(sysbase);
    AROS_USERFUNC_EXIT
}

#define PLAT_OWN_ENTRY
#include "../os3/plat_os3.c"

static int plat_aros_entry(struct ExecBase *sysbase)
{
    struct Process *me;

    SysBase = sysbase;
    me = (struct Process *)FindTask(NULL);
    DOSBase = (struct DosLibrary *)OpenLibrary((CONST_STRPTR)"dos.library", 39);
    if (!DOSBase) {
        /* senza dos non si puo' rispondere al pacchetto: lo si consuma */
        WaitPort(&me->pr_MsgPort);
        GetMsg(&me->pr_MsgPort);
        return 0;
    }
    handler_main(NULL);
    CloseLibrary((struct Library *)DOSBase);
    return 0;
}
