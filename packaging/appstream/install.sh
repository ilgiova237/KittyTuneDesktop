#!/bin/sh
# Install only metadata into a packaging staging root, never the running system.
set -eu
root=${1:?Usage: install.sh STAGING_ROOT}
[ -d "$root" ] || { echo 'Staging root must already exist' >&2; exit 1; }
root=$(cd "$root" && pwd)
[ "$root" != / ] || { echo 'Refusing to modify the host root' >&2; exit 1; }
source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
install -Dm644 "$source_dir/io.github.alan7383.KittyTuneDesktop.metainfo.xml" \
    "$root/usr/share/metainfo/io.github.alan7383.KittyTuneDesktop.metainfo.xml"
