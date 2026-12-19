#!/bin/sh
# package-apkg.sh: the APKG packages (arospkg, AROS's package manager:
# apkg in the Shell, PkgManager on Workbench) of a release, from the native
# AROS archives of make dist-aros, so the programs inside are the bytes of
# those archives.
#
#   sh tools/package-apkg.sh [version]   -> build/apkg-<version>/
#
# Needs python3 >= 3.11, an lha that unpacks (LHA, default lha) and
# apkg-pack.pyz in $APKG_PACK (default ~/amiga-dev/tools/apkg-pack/;
# https://github.com/tomaszstaniak/arospkg/blob/main/docs/guide/authoring.md).
# One NG-nfs-handler-<version>-<lane>-apkg.zip per variant, to upload
# unchanged to the GitHub release and submit with "apkg-pack submit <url>".
#
# The catalogue holds one package per (id, CPU, ABI): i386 v0, x86_64 v11
# (AROS One), x86_64 v1 and aarch64 v1, the last two for AROS built from the
# current sources. The Raspberry Pi's AROS built before 2026-11-24 is
# aarch64 v1 too, but its build does not run on the newer one: the
# catalogue has room for one, and it goes to the current AROS.
#
# apkg installs the drawer as SYS:Packages/ng-nfs-handler and puts nothing
# in L: or C:. NFSPrefs then uses the handler and NFSDismount of its own
# drawer and writes the handler's full path in the mountlists (core.c,
# find_tools). Install stays out (it would copy into the system behind
# apkg's back) and so does Source/ (the [source] entry points at the tag).
#
# NG-nfs-handler -- LGPL-2.1
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
VERSION=${1:-$(sed -n 's/.*PKG_VERSION "\([0-9.]*\)".*/\1/p' "$ROOT/src/dos/version.h")}
REVISION=${REVISION:-1}
TAG=${TAG:-v$VERSION-aros}
APKG_PACK=${APKG_PACK:-$HOME/amiga-dev/tools/apkg-pack/apkg-pack.pyz}
LHA=${LHA:-lha}
PY=${PYTHON:-python3}
OUT="$ROOT/build/apkg-$VERSION"

[ -f "$APKG_PACK" ] || { echo "ERROR: apkg-pack.pyz not found at $APKG_PACK" >&2; exit 1; }
$PY -c 'import sys; sys.exit(sys.version_info < (3, 11))' ||
    { echo "ERROR: $PY is older than 3.11 (set PYTHON)" >&2; exit 1; }
rm -rf "$OUT"; mkdir -p "$OUT"

# The commit of the release tag dates the zip members: same archives, same
# bytes.
EPOCH=$(git -C "$ROOT" log -1 --format=%ct "$TAG^{commit}" 2>/dev/null || true)
if [ -z "$EPOCH" ]; then
    echo "WARNING: no tag $TAG yet: the zips are dated now" >&2
    EPOCH=$(date +%s)
fi

# lane  arch  abi
LANES='i386 i386 v0
x86_64 x86_64 v11
x86_64-v1 x86_64 v1
aarch64-new aarch64 v1'

echo "$LANES" | while read -r lane arch abi; do
    lha_file="$ROOT/build/NG-nfs-handler-AROS-$lane.lha"
    [ -f "$lha_file" ] || { echo "ERROR: $lha_file missing (make ... AROS_LANE=$lane dist-aros)" >&2; exit 1; }
    work="$OUT/work-$lane"
    mkdir -p "$work/x" "$work/pkg"
    (cd "$work/x" && "$LHA" xq "$lha_file")
    src="$work/x/NG-nfs-handler"
    dst="$work/pkg/NG-nfs-handler"
    mkdir -p "$dst"
    for f in L C Storage Docs NFSPrefs NFSPrefs.info NG-nfs-handler.readme NG-nfs-handler.readme.info; do
        cp -R "$src/$f" "$dst/$f"
    done
    cp "$work/x/NG-nfs-handler.info" "$work/pkg/NG-nfs-handler.info"

    case "$lane" in
        i386)        when='"For the 32-bit AROS with ABI v0, as AROS One x86.",' ;;
        x86_64)      when='"For AROS One x86_64 and other ABIv11 systems.",' ;;
        x86_64-v1)   when='"For AROS x86_64 with ABIv1: current nightlies, AROS.games.",' ;;
        aarch64-new) when='"For the Raspberry Pi AROS built on 2026-11-24 or later.",' ;;
    esac
    cat > "$dst.arospkg.toml" <<EOF
id              = "ng-nfs-handler"
version         = "$VERSION"
revision        = $REVISION
summary         = "NFSv3 client filesystem: mount NFS exports as AmigaDOS volumes"
category        = "driver/filesystem"
license         = "LGPL-2.1"
kind            = "app"
arch            = "$arch"
abi             = "$abi"
subdir          = "NG-nfs-handler"
icon            = "NG-nfs-handler.info"
depends         = []
depends_checked = true
post_install_notes = [
  $when
  "Start NFSPrefs from the drawer: it finds the servers, lists their exports, mounts them",
  "and saves mountlists. It uses the handler and NFSDismount of this drawer.",
  "Start your TCP/IP stack before mounting. The manual is in Docs.",
]

[source]
repository = "https://github.com/kaffeine1/ng-nfs-handler"
revision   = "$TAG"

[launch]
executable = "NFSPrefs"
mode       = "workbench"
EOF
    $PY "$APKG_PACK" check "$dst"
    out="$OUT/NG-nfs-handler-$VERSION-$lane-apkg.zip"
    SOURCE_DATE_EPOCH=$EPOCH $PY "$APKG_PACK" build "$dst" --output "$out"
    $PY "$APKG_PACK" check "$out"
    echo "ok $out"
done
( cd "$OUT" && shasum -a 256 ./*.zip | sed 's| \./| |' > SHA256SUMS-apkg.txt && cat SHA256SUMS-apkg.txt )
