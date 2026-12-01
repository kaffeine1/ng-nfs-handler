/* config.h per libnfs su AmigaOS 3.x (m68k, bebbo-gcc + libnix + NDK 3.2)
 * NG-nfs-handler -- LGPL-2.1
 * Copyright (C) 2026 VagaPPC (Benedetto Lorello) */
#ifndef NG_LIBNFS_CONFIG_H
#define NG_LIBNFS_CONFIG_H

#define HAVE_UNISTD_H        1
#define HAVE_STRINGS_H       1
#define HAVE_STRING_H        1
#define HAVE_STDLIB_H        1
#define HAVE_STDINT_H        1
#define HAVE_INTTYPES_H      1
#define HAVE_SYS_TYPES_H     1
#define HAVE_SYS_STAT_H      1
#define HAVE_SYS_TIME_H      1
#define HAVE_SYS_SOCKET_H    1
#define HAVE_SYS_IOCTL_H     1
#define HAVE_NETINET_IN_H    1
#define HAVE_NETINET_TCP_H   1
#define HAVE_ARPA_INET_H     1
#define HAVE_NETDB_H         1
#define HAVE_SOCKADDR_LEN    1

/* NON definiti di proposito: HAVE_MULTITHREADING, HAVE_LIBKRB5, HAVE_TLS,
 * HAVE_RDMA, HAVE_NFS4_2, HAVE_POLL_H (usiamo il nostro poll su WaitSelect) */

/* AROS: sys/socket.h ha gia' struct sockaddr_storage negli SDK recenti
 * (x86_64, aarch64), non in quello i386 ABIv0 */
#if defined(__AROS__) && defined(__has_include)
#if __has_include(<sys/_sockaddr_storage.h>)
#define HAVE_SOCKADDR_STORAGE 1
#endif
#endif

/* AROS: O_RDONLY 1, O_WRONLY 2, O_RDWR 3 (aros/posixc/fcntl.h), non 0, 1,
 * 2 come su POSIX. libnfs e l'handler provano la modalita' con flags & O_RDWR
 * e contano su O_RDONLY == 0: con i valori di AROS una apertura in sola
 * lettura chiedeva anche la scrittura (ACCESS) e, su un file senza permesso
 * di lettura, l'handler ripeteva l'apertura all'infinito (CPU al 100%, nessuna
 * risposta al pacchetto). Questi flag passano solo tra l'handler e libnfs,
 * mai alla open() di AROS: valori POSIX per tutti. */
#ifdef __AROS__
#include <fcntl.h>
#undef O_RDONLY
#undef O_WRONLY
#undef O_RDWR
#undef O_ACCMODE
#define O_RDONLY  0
#define O_WRONLY  1
#define O_RDWR    2
#define O_ACCMODE 3
#endif

/* evita i prototipi di arpa/inet.h che collidono con le inline di bsdsocket */
#define __NO_NET_API         1

#ifndef _U_
#define _U_
#endif

#endif
