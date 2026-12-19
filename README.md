# NG-nfs-handler

NFSv3 client filesystem handler for AmigaOS, MorphOS and AROS (68k, i386, x86_64, aarch64). It mounts NFS exports (e.g. from
a Linux server) as a normal AmigaDOS volume: put `nfs-handler` in `L:`, mount
it with a mountlist, unmount it with `NFSDismount` (AmigaOS 3.x, MorphOS) or
`C:Dismount` (AmigaOS 4.1).

**Status: 1.2.5.** Works on AmigaOS 3.x (68020+), AmigaOS 4.1, MorphOS and AROS
68k / ApolloOS (with the AmigaOS 3.x binary).
Verified on a Vampire V4 with Roadshow, in Amiberry, on an
AmigaOne X5000 (AmigaOS 4.1 FE, clib4), on a Mac mini G4 (MorphOS 3.21) and
on ApolloOS (AROS 68k) on a Vampire V4.
Native AROS builds (i386 ABIv0, x86_64 ABIv11, x86_64 ABIv1, aarch64 for
AROS built before and from 2026-11-24) tested in QEMU, see
[Native AROS](#native-aros) and [Building](#building).

## Features

- NFSv3 over TCP, based on [libnfs](https://github.com/sahlberg/libnfs) 8.1.0
  (vendored, unmodified)
- read/write: files, directories, rename, delete, protection, dates, links
- Amiga protection bits (HSPA), comments and dates kept in `.uaem` and
  `_UAEFSDB.___` files, compatible with WinUAE, FS-UAE, Amiberry and E-UAE
- time zone with daylight saving time per date (POSIX `TZ`, or the system's)
- case-insensitive names (optional), Latin-1 ⇄ UTF-8 name conversion with
  reversible `%XX` escapes
- DOS notification (StartNotify) by polling
- lazy mount and automatic reconnection after a server restart
- clean unmount (`NFSDismount` on OS3, `C:Dismount` on OS4, also with files
  or locks still open), self-termination after `Assign ... DISMOUNT`
- AmigaOS 4.1 and MorphOS: 64-bit packets (files larger than 4 GB)
- AmigaOS 4.1: options also as tooltypes in the icon of the mountlist
- NFSPrefs: one 68k MUI program for all systems to create, mount and
  unmount volumes, with NFS server search (broadcast to the portmapper)
  and export list; native AROS builds (i386, x86_64, aarch64) with Zune
- OS3 and MorphOS: no startup code and no libnix inside the handler (own mini
  libc on an exec memory pool); OS4: clib4

User documentation: [doc/nfs-handler.txt](doc/nfs-handler.txt) (English),
[doc/nfs-handler.it.txt](doc/nfs-handler.it.txt) (Italiano).

## Native AROS

The handler built from this tree running on native AROS in QEMU, with a macOS
NFS export as the server. A Shell mounts the volume, runs `Info` and `List`,
reads a file, writes a new one and copies a file on the server. Wanderer then
opens the new drawer. The copies match the originals byte for byte (`cmp` on
the server). The aarch64 machine (an emulated Raspberry Pi 3) has no real-time
clock, so its dates show as 1978.

| | Shell | Wanderer |
|---|---|---|
| i386 (ABIv0) | ![i386 Shell](doc/screenshots/aros-i386-shell.png) | ![i386 Wanderer](doc/screenshots/aros-i386-wanderer.png) |
| x86_64 (ABIv11) | ![x86_64 Shell](doc/screenshots/aros-x86_64-shell.png) | ![x86_64 Wanderer](doc/screenshots/aros-x86_64-wanderer.png) |
| aarch64 | ![aarch64 Shell](doc/screenshots/aros-aarch64-shell.png) | ![aarch64 Wanderer](doc/screenshots/aros-aarch64-wanderer.png) |

NFSPrefs and NFSDismount are built natively too. In the same VMs NFSPrefs
lists the exports of the server, saves a mountlist in `DEVS:DOSDrivers` (with
its icon) and mounts it:

![NFSPrefs on native AROS](doc/screenshots/aros-nfsprefs.png)

Unmount (NFSDismount, or the Unmount button of NFSPrefs) works with Wanderer
running. Wanderer keeps a notification on the root of every volume and ends
it only when the volume icon goes away, so on AROS, when `ACTION_DIE` finds
no open locks or files but only notifications, the handler removes the volume
first and answers when the notifications are gone. If a Wanderer window of
the volume is still open, after a few seconds the volume comes back and the
unmount is refused ("object is in use"): close the window and try again.

## Building

Cross-compiled on Linux. AmigaOS 3.x: [bebbo's amiga-gcc](https://github.com/bebbo/amiga-gcc)
(m68k-amigaos-gcc 6.5), set `M68K_PREFIX` if it is not in the default location.
AmigaOS 4.1: adtools ppc-amigaos-gcc with the clib4 SDK, set `OS4_SDK` if needed.
MorphOS: ppc-morphos-gcc built from [AmigaPorts](https://github.com/AmigaPorts/ppc-morphos-gcc)
with the official SDK, set `MOS_PREFIX` if needed.
The default toolchain paths come from `$(AMIGA_CROSS)/env.mk`.
AROS (native): the `<arch>-aros-gcc` crosstools made by an AROS build, with
`AROS_ARCH` = `i386`, `x86_64` or `aarch64`. `AROS_TOOLCHAIN` is the directory
of the compiler (if it is not in the `PATH`), `AROS_SDK` the `Development`
(or `Developer`) drawer of the AROS release the handler will run on: the
SDK must match the system (ABIv0 for i386, ABIv11 for x86_64), mixing them
gives wrong library calls. `AROS_LANE` builds a variant of the same
processor in its own `build/aros-<lane>` drawer and archive: `x86_64-v1`
for x86_64 ABIv1 (current AROS, AROS.games), with the crosstools of an AROS
master build and no `AROS_SDK`, and `aarch64-new` for the Raspberry Pi with
AROS built from 2026-11-24 (`struct Task` lost `tc_SpinLock` then), with
`AROS_SDK` the `Developer` drawer of such a build.

    make                       # build/os3/: nfs-handler, NFSDismount, nfsls, NotifyTest, NFSPrefs
    make PLATFORM=os4 handler  # build/os4/nfs-handler
    make PLATFORM=mos handler  # build/mos/nfs-handler
    make PLATFORM=aros AROS_ARCH=x86_64 AROS_SDK=/path/to/AROS/Development
                               # build/aros-x86_64/: nfs-handler, NFSDismount, NFSPrefs
                               # (also i386, aarch64; "handler" for the handler only)
    make dist                  # build/nfs-handler_<version>.lha: OS3, OS4, MorphOS binaries, docs, sources
    make PLATFORM=aros AROS_ARCH=x86_64 AROS_SDK=... LHA=/path/to/lha dist-aros
                               # build/NG-nfs-handler-AROS-x86_64.lha (also i386, aarch64)
    make PLATFORM=aros AROS_ARCH=aarch64 AROS_LANE=aarch64-new AROS_SDK=... dist-aros
                               # build/NG-nfs-handler-AROS-aarch64-new.lha (also x86_64-v1)

The native AROS archives have one processor each, as EdgeSnap's. Their
`Install` is a Shell script (`dist/Install-AROS`) that its icon runs through
IconX: it checks the processor, asks to accept the licence and copies
`L:nfs-handler`, `C:NFSDismount`, `SYS:Prefs/NFSPrefs`, an example mountlist
in `SYS:Storage/DOSDrivers` and the manual. The icons are in AROS's PNG
format (`tools/aros_icons.py`, from the classic ones). `LHA` must be an
encoder (the `lha` of jca02266); Lhasa only extracts.

The same drawer works without installing it, as the AROS package manager
(arospkg) puts it in `SYS:Packages`: when `L:nfs-handler` or
`C:NFSDismount` is missing, NFSPrefs uses the copies in its own drawer
(`L/` and `C/` beside it) and writes the full path of the handler in the
mountlists it saves.

### Building on the Amiga

`Makefile.amiga` builds natively with GNU make and the Unix environment of
each SDK (sh, mkdir, rm, cp, cat): bebbo's gcc on AmigaOS 3.x, the
AmigaOS 4.1 SDK with clib4, the official MorphOS SDK. The platform is
detected with `uname`, or given with `PLATFORM=`.

    make -f Makefile.amiga                  # os3: nfs-handler, NFSPrefs, nfsls, NFSDismount, NotifyTest, pktlog-handler
    make -f Makefile.amiga PLATFORM=os4     # build/os4/nfs-handler (OS4_SDK=SDK: by default)
    make -f Makefile.amiga PLATFORM=mos     # build/mos/nfs-handler

NFSPrefs and the tools are 68k programs (they also run on OS4 and MorphOS)
and are built only with the 68k gcc. On AmigaOS 4.1 gcc must know
`-mcrt=clib4` (adtools gcc 11 or later); older SDK compilers stop with
"Invalid C runtime library". Options: `CC=` (default `gcc`),
`LIBDIRS="-L..."` if gcc does not find libamiga/libnix, `BUILD_NUM=` and
`BUILD_DATE=` for the version string. The release archive (`make dist`) is
made on Linux only.

## Layout

| Path | Content |
|------|---------|
| `src/dos/` | the handler: DOS packet loop, locks, files, notify, reconnection |
| `src/platform/` | per-system layer: startup, libc, timer, DosList (`os3/`, `os4/`, `mos/`, `aros/`) |
| `src/net/` | `config.h` and `aros_compat.h`: libnfs on bsdsocket.library (poll, getaddrinfo, fcntl, readv/writev) |
| `src/libc/` | minimal libc used by the handler |
| `src/prefs/` | NFSPrefs: MUI interface (`nfsprefs.c`), mountlists and commands (`core.c`), exports and server search with libnfs (`exports.c`) |
| `libnfs/` | libnfs 8.1.0, unmodified (see `libnfs/VENDOR.txt`) |
| `tools/` | `NFSDismount`, `nfsls`, `NotifyTest`, `bin2h` (xxd -i for native builds), `pktlog-handler` (packet logger used to study DOS behaviour), `nfsprefs_icon.py` (icon of NFSPrefs) |
| `test/` | AmigaDOS test scripts and mountlists |
| `dist/` | release files: Aminet readme, Installer script with icon, `OS3/`, `OS4/` and `MOS/` example mountlists with icons; for native AROS `Install-AROS`, `NG-nfs-handler-AROS.readme` and `AROS/` |

## License

GNU Lesser General Public License 2.1 (see `COPYING`). libnfs is LGPL 2.1 /
BSD (see `libnfs/COPYING`); clib4 (OS4) is BSD 3-Clause.

Copyright (C) 2026 VagaPPC (Benedetto Lorello)
